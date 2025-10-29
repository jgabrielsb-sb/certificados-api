


class ServiceException(Exception):
    """
    Base exception for all service exceptions
    """
    pass

class NotFoundException(ServiceException):
    """
    Exception raised when the requested element has
    not been found
    """
    def __init__(
        self,
        resource: str,
        identifier: str,
    ):
        msg = f"{resource} not found: {identifier}"
        super.__init__(msg)
        self.resource = resource
        self.identifier = identifier