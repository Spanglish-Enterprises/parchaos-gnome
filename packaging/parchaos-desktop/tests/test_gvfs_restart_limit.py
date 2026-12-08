# SPDX-License-Identifier: GPL-3.0-or-later
# Tests for the gvfs-metadata restart-limit drop-in (ticket #206). Run:
#   python3 packaging/parchaos-desktop/tests/test_gvfs_restart_limit.py
import configparser
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DROPIN = os.path.join(HERE, '..', 'files', '10-parchaos-restart-limit.conf')
SPEC = os.path.join(HERE, '..', 'parchaos-desktop.spec')
INSTALLED = '/usr/lib/systemd/user/gvfs-metadata.service.d/10-parchaos-restart-limit.conf'

failures = 0


def check(ok, what):
    global failures
    if not ok:
        failures += 1
        print(f'FAIL {what}')


check(os.path.isfile(DROPIN), 'drop-in exists')

conf = configparser.ConfigParser(interpolation=None)
conf.optionxform = str
with open(DROPIN, encoding='utf-8') as f:
    conf.read_file(f)
check(conf.has_option('Unit', 'StartLimitIntervalSec') and conf.get('Unit', 'StartLimitIntervalSec') == '60',
      'Unit StartLimitIntervalSec=60')
check(conf.has_option('Unit', 'StartLimitBurst') and conf.get('Unit', 'StartLimitBurst') == '5',
      'Unit StartLimitBurst=5')
check(conf.has_option('Service', 'RestartSec') and conf.get('Service', 'RestartSec') == '2',
      'Service RestartSec=2')
check(not conf.has_option('Service', 'ExecStart'), 'ExecStart is not changed')
check(not conf.has_option('Service', 'StartLimitBurst') and not conf.has_option('Unit', 'RestartSec'),
      'keys are in their own sections only')

with open(SPEC, encoding='utf-8') as f:
    spec = f.read()
name = '10-parchaos-restart-limit.conf'
sources = [l for l in spec.splitlines() if l.startswith('Source') and l.split(':', 1)[1].strip() == name]
check(len(sources) == 1, 'spec has one Source line for the drop-in')
if sources:
    macro = '%{' + sources[0].split(':', 1)[0].replace('Source', 'SOURCE') + '}'
    install = [l for l in spec.splitlines() if l.startswith('install ') and macro in l]
    check(len(install) == 1 and 'gvfs-metadata.service.d/' + name in install[0]
          and install[0].split()[-1].startswith('%{buildroot}%{_userunitdir}/'),
          'spec installs the drop-in under the user unit directory')
files = spec[spec.index('\n%files\n'):spec.index('\n%changelog')]
check('%{_userunitdir}/gvfs-metadata.service.d/' + name in files, 'spec lists the drop-in in %files')
check('Ticket #206' in spec[spec.index('%changelog'):], 'changelog mentions Ticket #206')
check(INSTALLED.endswith('/gvfs-metadata.service.d/' + name), 'target path is the packaged one')

print('gvfs-restart-limit: all checks passed' if failures == 0 else f'gvfs-restart-limit: {failures} check(s) failed')
sys.exit(0 if failures == 0 else 1)
