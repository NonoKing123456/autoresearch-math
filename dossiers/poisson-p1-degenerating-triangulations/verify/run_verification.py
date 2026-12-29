import argparse

from mesh_checks import mesh_checks
from path_checks import balance_checks, cap_checks, moment_checks, patch_checks
from spline_checks import hessian_checks, moments_checks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('section', nargs='?', default='all',
                        choices=('all','caps','balance','patch','windows','mesh','splines'))
    section = parser.parse_args().section
    checks = {'caps':(cap_checks,), 'balance':(balance_checks,), 'patch':(patch_checks,),
              'windows':(moment_checks,), 'mesh':(mesh_checks,),
              'splines':(hessian_checks,moments_checks)}
    for name, routines in checks.items():
        if section in ('all',name):
            for check in routines:
                check()
    if section == 'all':
        print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
