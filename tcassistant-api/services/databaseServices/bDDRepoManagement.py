from database.database_helper import DatabaseHelper

class BDDRepoDBManagement:
    def __init__(self):
        self.database_helper = DatabaseHelper('bdd-repos')

    def add_repo(self, repo_name: str) -> int:
        return self.database_helper.insert_row_with_id((repo_name,))

    def get_repos(self) -> list[str]:
        return [row["repo"] for row in self.database_helper.fetch_all()]

    def clear_repos(self) -> bool:
        return self.database_helper.delete()
