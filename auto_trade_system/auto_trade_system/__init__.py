try:
    import pymysql  # type: ignore

    pymysql.install_as_MySQLdb()
except Exception:
    # Allow running without PyMySQL during initial setup/migrations planning
    pass

