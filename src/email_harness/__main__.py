"""Allow the harness to run as ``python -m email_harness``."""

from .agent import main


if __name__ == "__main__":
    # The same main function is also used by the email-harness console command.
    main()
