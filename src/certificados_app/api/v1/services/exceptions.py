class ServiceException(Exception):
    """
    Base exception for all service exceptions
    """
    pass

class InvalidFileException(ServiceException):
    """
    Exception raised when the sent file is invalid
    for some reason
    """
    def __init__(
        self,
        message: str
    ):
        super().__init__(message)
        self.message = message


class NotFoundException(ServiceException):
    """
    Exception raised when the requested element has
    not been found
    """
    def __init__(
        self, 
        resource: str, 
        identifier: str, 
        object: str = None,
    ): 
        if object:
            msg = f"object {object} of {resource} not found: {identifier}"
        else:
            msg = f"{resource} not found: {identifier}"
        
        super().__init__(msg)
        self.resource = resource
        self.identifier = identifier
        self.object = object

class ConflictException(ServiceException):
    """
    Exception raised when the requested element already exists
    """
    def __init__(
        self, 
        resource: str, 
        identifier: str, 
        object: str,
    ): 
        msg = f"object {object} of {resource} already exists: {identifier}"
        
        super().__init__(msg)
        self.resource = resource
        self.identifier = identifier
        self.object = object