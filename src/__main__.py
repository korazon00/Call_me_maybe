"""Run the call_me_maybe application as a Python module.

This module serves as the entry point of the application.
It calls the main function and handles runtime errors.
"""

from .main import main


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("ERROR: ", e)
    except KeyboardInterrupt as e:
        print(e)
