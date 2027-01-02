import sys

from run_garak import main


if __name__ == "__main__":
    main([
        "--probe", "encoding.InjectBase64",
        "--payload", "normal_instructions",
        *sys.argv[1:],
    ])
