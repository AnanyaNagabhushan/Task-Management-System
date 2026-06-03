import requests


class APIClient:
    """
    A simple and robust API client to interact with the Flask Task Management backend.
    Handles authentication, todos, items, and provides a consistent interface for API requests.
    """

    def __init__(self, base_url="http://127.0.0.1:5000"):
        """
        Initialize the API client.

        Args:
            base_url: The base URL of the backend server.
        """
        self.base_url = base_url.rstrip("/")
        self.token = None
        self.timeout = 8

    # Token / Headers    
    def set_token(self, token: str):
        """
        Save the access token for authenticated requests.

        Args:
            token: JWT or API token string.
        """
        self.token = token

    def get_headers(self):
        """
        Return the headers for API requests, including Authorization if token exists.
        """
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    # Response Wrapper    
    def _parse_resp(self, resp):
        """
        Parse the response from the server into JSON or fallback to plain text.

        Args:
            resp: Response object from requests library.

        Returns:
            A tuple of (parsed data, status code).
        """
        try:
            data = resp.json()
        except Exception:
            data = {"message": resp.text or ""}
        return data, resp.status_code

    
    # Generic HTTP Methods
    
    def post(self, endpoint: str, data: dict = None):
        """
        Send a POST request to the given endpoint.

        Args:
            endpoint: API endpoint path.
            data: JSON data to send.

        Returns:
            Tuple of (response data, status code)
        """
        url = f"{self.base_url}{endpoint}"
        try:
            resp = requests.post(
                url, json=data or {}, headers=self.get_headers(), timeout=self.timeout
            )
            return self._parse_resp(resp)
        except requests.RequestException as e:
            return {"message": str(e)}, 0

    def get(self, endpoint: str, params: dict = None):
        """
        Send a GET request to the given endpoint.

        Args:
            endpoint: API endpoint path.
            params: Query parameters.

        Returns:
            Tuple of (response data, status code)
        """
        url = f"{self.base_url}{endpoint}"
        try:
            resp = requests.get(
                url,
                headers=self.get_headers(),
                params=params or {},
                timeout=self.timeout,
            )
            return self._parse_resp(resp)
        except requests.RequestException as e:
            return {"message": str(e)}, 0

    def put(self, endpoint: str, data: dict = None):
        """
        Send a PUT request to the given endpoint.

        Args:
            endpoint: API endpoint path.
            data: JSON data to update.

        Returns:
            Tuple of (response data, status code)
        """
        url = f"{self.base_url}{endpoint}"
        try:
            resp = requests.put(
                url, json=data or {}, headers=self.get_headers(), timeout=self.timeout
            )
            return self._parse_resp(resp)
        except requests.RequestException as e:
            return {"message": str(e)}, 0

    def delete(self, endpoint: str):
        """
        Send a DELETE request to the given endpoint.

        Args:
            endpoint: API endpoint path.

        Returns:
            Tuple of (response data, status code)
        """
        url = f"{self.base_url}{endpoint}"
        try:
            resp = requests.delete(
                url, headers=self.get_headers(), timeout=self.timeout
            )
            return self._parse_resp(resp)
        except requests.RequestException as e:
            return {"message": str(e)}, 0

    
    # Auth
    
    def login(self, email: str, password: str):
        """
        Login a user with email and password.

        Args:
            email: User email.
            password: User password.

        Returns:
            Tuple of (response data, status code)
        """
        data, status = self.post("/auth/login", {"email": email, "password": password})
        if status == 200 and data.get("access_token"):
            self.set_token(data["access_token"])
        return data, status

    def register(self, username: str, email: str, password: str):
        """
        Register a new user.

        Args:
            username: Name of the user.
            email: Email of the user.
            password: Password.

        Returns:
            Tuple of (response data, status code)
        """
        return self.post(
            "/auth/register", {"username": username, "email": email, "password": password}
        )

    def forgot_password(self, email: str):
        """
        Request a password reset email.

        Args:
            email: User email.

        Returns:
            Tuple of (response data, status code)
        """
        return self.post("/auth/forgot-password", {"email": email})

    def reset_password(self, email: str, password: str):
        """
        Reset the password for a user.

        Args:
            email: User email.
            password: New password.

        Returns:
            Tuple of (response data, status code)
        """
        return self.post("/auth/reset-password", {"email": email, "password": password})

    
    # Todos
    
    def get_todos(self, page: int = 1, per_page: int = 50):
        """
        Fetch todos with pagination.

        Args:
            page: Page number.
            per_page: Number of todos per page.

        Returns:
            Tuple of (list of todos, status code)
        """
        data, status = self.get("/todos", params={"page": page, "per_page": per_page})
        if status != 200:
            return [], status
        if isinstance(data, dict) and "todos" in data:
            return data["todos"], status
        elif isinstance(data, list):
            return data, status
        else:
            return [], status

    def create_todo(self, title: str, description: str = ""):
        """
        Create a new todo.

        Args:
            title: Title of the todo.
            description: Optional description.

        Returns:
            Tuple of (created todo data, status code)
        """
        data, status = self.post("/todos", {"title": title, "description": description})
        if status != 200:
            return None, status
        return data, status

    def update_todo(self, todo_id: int, title: str = None, description: str = None, status: str = None):
        """
        Update an existing todo.

        Args:
            todo_id: ID of the todo.
            title: Optional new title.
            description: Optional new description.
            status: Optional new status.

        Returns:
            Tuple of (updated todo data, status code)
        """
        payload = {}
        if title:
            payload["title"] = title
        if description:
            payload["description"] = description
        if status:
            payload["status"] = status
        data, status = self.put(f"/todos/{todo_id}", payload)
        return data, status

    def delete_todo(self, todo_id: int):
        """
        Delete a todo.

        Args:
            todo_id: ID of the todo.

        Returns:
            Tuple of (response data, status code)
        """
        return self.delete(f"/todos/{todo_id}")

    def bulk_update_todos(self, todo_ids: list, action: str, status: str = None):
        """
        Perform bulk actions on multiple todos.

        Args:
            todo_ids: List of todo IDs.
            action: Action type ('delete' or 'update').
            status: Optional new status for update.

        Returns:
            Tuple of (response data, status code)
        """
        payload = {"todo_ids": todo_ids, "action": action}
        if status:
            payload["status"] = status
        return self.put("/todos", payload)

    
    # Items
    
    def get_items(self, todo_id: int):
        """
        Fetch items for a specific todo.

        Args:
            todo_id: ID of the todo.

        Returns:
            Tuple of (list of items, status code)
        """
        data, status = self.get(f"/todos/{todo_id}/items")
        if status != 200:
            return [], status
        if isinstance(data, dict) and "items" in data:
            return data["items"], status
        elif isinstance(data, list):
            return data, status
        else:
            return [], status

    def create_item(self, todo_id: int, content: str, due_date: str = None, status: str = "Pending"):
        """
        Create a new item under a todo.

        Args:
            todo_id: ID of the parent todo.
            content: Content of the item.
            due_date: Optional due date.
            status: Item status, default is "Pending".

        Returns:
            Tuple of (created item data, status code)
        """
        payload = {"content": content, "status": status}
        if due_date:
            payload["due_date"] = due_date
        data, status = self.post(f"/todos/{todo_id}/items", payload)
        if status != 200:
            return None, status
        return data, status

    def update_item(self, todo_id: int, item_id: int, content: str = None, status: str = None, due_date: str = None):
        """
        Update an existing item.

        Args:
            todo_id: ID of the parent todo.
            item_id: ID of the item.
            content: Optional new content.
            status: Optional new status.
            due_date: Optional new due date.

        Returns:
            Tuple of (updated item data, status code)
        """
        payload = {}
        if content:
            payload["content"] = content
        if status:
            payload["status"] = status
        if due_date:
            payload["due_date"] = due_date
        data, status = self.put(f"/todos/{todo_id}/items/{item_id}", payload)
        return data, status

    def delete_item(self, todo_id: int, item_id: int):
        """
        Delete an item.

        Args:
            todo_id: ID of the parent todo.
            item_id: ID of the item.

        Returns:
            Tuple of (response data, status code)
        """
        return self.delete(f"/todos/{todo_id}/items/{item_id}")

    def bulk_update_items(self, item_ids: list, action: str):
        """
        Perform bulk actions on multiple items.

        Args:
            item_ids: List of item IDs.
            action: Action type ('delete' or 'update').

        Returns:
            Tuple of (response data, status code)
        """
        payload = {"item_ids": item_ids, "action": action}
        data, status = self.put("/todos/items/bulk", payload)
        return data, status

    
    # Logout
    
    def logout(self):
        """
        Logout the current user.

        Returns:
            Tuple of (response data, status code)
        """
        return self.post("/auth/logout")
