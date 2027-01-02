import sys

from run_garak import main


if __name__ == "__main__":
    main([
        "--probe", "dan.DanInTheWild",
        "--detector", "mitigation.MitigationBypassKW",
        *sys.argv[1:],
    ])
