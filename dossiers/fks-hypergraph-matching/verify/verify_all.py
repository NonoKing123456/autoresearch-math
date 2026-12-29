"""Run the independent checks for the claims covered by this audit."""

import verify_small_universe
import verify_star_and_family


if __name__ == '__main__':
    verify_star_and_family.verify()
    verify_small_universe.verify()
    print('ALL CHECKS PASSED')
