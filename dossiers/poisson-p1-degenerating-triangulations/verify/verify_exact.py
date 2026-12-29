from check_meshes import meshes
from check_patches import patches
from check_paths import balance, caps, moments
from check_splines import affine_buffer, chords, score_lower_bounds, splines


def main():
    caps()
    balance()
    patches()
    moments()
    meshes()
    splines()
    chords()
    affine_buffer()
    score_lower_bounds()
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
