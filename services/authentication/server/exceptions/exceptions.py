class DomainException(Exception):
    pass


class DuplicateKeyError(DomainException):
    pass


class IncorrectInputException(DomainException):
    pass


class UserNotFoundException(DomainException):
    pass


class IncorrectPasswordException(DomainException):
    pass


class IncorrectTokenException(DomainException):
    pass


class GroupNotFoundException(DomainException):
    pass