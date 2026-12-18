# Notes

This domain demonstrates writing and reading a note. `controller.py` maps HTTP
requests and responses, `service.py` owns the use case and its logging, and
`repository.py` owns SQLAlchemy Core statements and transaction boundaries.
Engine configuration, migrations, and health checks are application concerns.
