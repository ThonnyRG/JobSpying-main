import pandas as pd
from jobspy import scrape_jobs
from rich.console import Console

COLUMNS = ["site", "job_url", "title", "company", "location", "date_posted"]

console = Console()
class JobSearcher:
    def __init__(
        self,
        search_term: str,
        location: str,
        country: str,
        levels: list[str] | None = None,
        modes: list[str] | None = None,
    ) -> None:
        if not search_term:
            raise ValueError("You must provide at least one role to search for.")

        self.search_term = search_term
        self.levels = levels or []
        self.modes = modes or []
        self.location = location
        self.country = country

    def _build_search_term(self) -> str:
        """Combine each group with OR; the groups are combined with AND."""
        groups = [self.search_term, self.levels, self.modes]
        return " ".join(
            "(" + " OR ".join(f'"{tag}"' for tag in group) + ")"
            for group in groups
            if group
        )

    def _build_google_term(self) -> str:
        """Google works better with a simple phrase."""
        words = [group[0] for group in (self.search_term, self.levels, self.modes) if group]
        return f"{' '.join(words)} in {self.location} from yesterday"

    def get_job_vacancies(self) -> pd.DataFrame:
        """Search for job vacancies and return a DataFrame with the results."""
        jobs = scrape_jobs(
            site_name=["indeed", "linkedin", "glassdoor", "google"],
            search_term=self._build_search_term(),
            google_search_term=self._build_google_term(),
            location=self.location,
            country_indeed=self.country,
            results_wanted=100,
            hours_old=24,
        )

        if jobs.empty:
            return pd.DataFrame(columns=COLUMNS)

        return (
            jobs.reindex(columns=COLUMNS)
            .drop_duplicates(subset="job_url")
            .reset_index(drop=True)
        )