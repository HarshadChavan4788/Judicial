class Session:
    """
    Simple in-memory session manager
    """

    current_user = None

    # ======================================
    # SET USER (after login)
    # ======================================
    @classmethod
    def set_user(cls, user_data):
        cls.current_user = user_data

    # ======================================
    # GET CURRENT USER
    # ======================================
    @classmethod
    def get_user(cls):
        return cls.current_user

    # ======================================
    # CHECK LOGIN STATUS
    # ======================================
    @classmethod
    def is_logged_in(cls):
        return cls.current_user is not None

    # ======================================
    # LOGOUT
    # ======================================
    @classmethod
    def logout(cls):
        cls.current_user = None