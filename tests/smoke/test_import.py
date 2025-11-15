def test_import_version_and_app():
    """Ensure the package imports and exposes a version and the CLI Typer app."""
    import portrait

    # package version should be present and non-empty
    assert hasattr(portrait, "__version__")
    assert isinstance(portrait.__version__, str)
    assert portrait.__version__ != ""

    # the CLI Typer app should be importable from the package entrypoint
    from portrait.main import app

    assert app is not None
