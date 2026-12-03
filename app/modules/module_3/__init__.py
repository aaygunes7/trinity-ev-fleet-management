# Kurucu metot
    def __init__(self, repository=None, storage=None):
        self.repository = repository if repository is not None else TripRepository()
        self.storage = storage if storage is not None else TripStorage()
        self._audit_log = []