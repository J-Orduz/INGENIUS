class MySQLUnitOfWork:
    """Unidad de trabajo opcional para casos que deban ser atómicos."""

    def __init__(self, connection):
        self.connection = connection

    def commit(self) -> None:
        self.connection.commit()

    def rollback(self) -> None:
        self.connection.rollback()
