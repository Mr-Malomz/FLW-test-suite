def test_import_and_version():
    import flw_test_suite

    assert hasattr(flw_test_suite, "__version__")

