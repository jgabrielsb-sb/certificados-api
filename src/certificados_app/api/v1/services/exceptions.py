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
        object: str = None,
    ): 
        if object:
            print("NJIJFK")
            msg = f"object {object} of {resource} not found: {identifier}"
        else:
            msg = f"{resource} not found: {identifier}"
        
        super().__init__(msg)
        self.resource = resource
        self.identifier = identifier
        self.object = object
