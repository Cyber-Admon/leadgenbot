class ICPProfile:
    def __init__(self, name, industries, roles, locations, company_size=None, keywords=None):
        self.name = name
        self.industries = industries
        self.roles = roles
        self.locations = locations
        self.company_size = company_size
        self.keywords = keywords or []

    def matches(self, company_data):
    
        industry_match = any(
            ind.lower() in company_data.get("industry", "").lower()
            for ind in self.industries
        )

        location_match = any(
            loc.lower() in company_data.get("location", "").lower()
            for loc in self.locations
        )

        keyword_match = any(
            kw.lower() in company_data.get("name", "").lower()
            for kw in self.keywords
        )

        return industry_match and location_match and keyword_match
