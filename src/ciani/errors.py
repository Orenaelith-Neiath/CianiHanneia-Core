class CianiError(Exception):
    """Base de todos los errores propios del proyecto."""


class InferenceError(CianiError):
    """Fallo al comunicarse con el servidor de inferencia."""


class IdentityNotFoundError(CianiError):
    """La identidad pedida no existe en ninguna fuente."""
