
class EC2Error(Exception):
    pass

class EC2CreationError(EC2Error):
    pass

class EC2DeletionError(EC2Error):
    pass

class EC2NotFoundError(EC2Error):
    pass