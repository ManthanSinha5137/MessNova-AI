
from services.remember_me_service import remember_me


class SessionManager:

    def __init__(self):
        self.current_user = None

    def create_session(self, user_data):
        self.current_user = {
            "id": user_data["id"],
            "name": user_data["name"],
            "email": user_data["email"],
            "role": user_data["role"],
            "must_change_password": user_data.get(
                "must_change_password", 0
            ),

            # College and Mess details
            "college_id": user_data.get("college_id"),
            "mess_id": user_data.get("mess_id"),

            # Manager-Coordinator relationship
            "created_by_manager_id": user_data.get(
                "created_by_manager_id"
            ),
        }

    def get_session(self):
        return self.current_user

    def is_logged_in(self):
        return self.current_user is not None

    def logout(self, clear_remember=False):
        self.current_user = None

        if clear_remember:
            remember_me.clear()

        return True


session = SessionManager()
