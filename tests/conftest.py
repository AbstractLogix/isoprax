"""Keep the historical flagship test module byte-exact and run it in its archive."""

# test_flagship_archive_integrity.py invokes all original tests in the immutable
# full-history checkout. Running them against the operational lock instead would
# falsely identify it as the original scientific environment.
collect_ignore = ["test_flagship_paper_integrity.py"]
