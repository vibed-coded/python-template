# Greetings

Greetings is the reference domain for the controller/service split. `controller.py` exposes `GET /greetings/{name}` and delegates to `service.py`, which builds and logs the greeting. Keep greeting behavior in the service and unexpected exceptions out of the controller's handling logic. This domain does not own health checks or request tracing.
