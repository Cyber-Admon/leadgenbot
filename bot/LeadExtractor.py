from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import json


class LeadExtractor:
    def __init__(self, icp_profile):
        """
        Initialize the LeadExtractor with an ICPProfile instance
        
        Args:
            icp_profile: An instance of ICPProfile containing search criteria
        """
        self.icp_profile = icp_profile
        self.driver = None
        self.leads = []
    
    def setup_driver(self, headless=True):
        """Setup Chrome WebDriver with appropriate options"""
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.maximize_window()
    
    def build_search_query(self, industry, location, role=None):
        """
        Build a Google Maps search query from ICP parameters
        
        Args:
            industry: Industry to search for
            location: Location to search in
            role: Optional role/business type keyword
        
        Returns:
            str: Formatted search query
        """
        query_parts = []
        
        if role:
            query_parts.append(role)
        
        query_parts.append(industry)
        
        if self.icp_profile.keywords:
            query_parts.extend(self.icp_profile.keywords[:2])  # Limit keywords to avoid too long queries
        
        query_parts.append(f"in {location}")
        
        return " ".join(query_parts)
    
    def search_google_maps(self, query, max_results=20):
        """
        Search Google Maps for the given query
        
        Args:
            query: Search query string
            max_results: Maximum number of results to extract
        
        Returns:
            list: List of extracted business data
        """
        results = []
        
        try:
            # Navigate to Google Maps
            self.driver.get("https://www.google.com/maps")
            time.sleep(2)
            
            # Find search box and enter query
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "searchboxinput"))
            )
            search_box.clear()
            search_box.send_keys(query)
            search_box.send_keys(Keys.RETURN)
            
            # Wait for results to load
            time.sleep(3)
            
            # Scroll through results to load more
            results_panel = self.driver.find_element(By.CSS_SELECTOR, "div[role='feed']")
            
            for _ in range(5):  # Scroll 5 times to load more results
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", results_panel)
                time.sleep(1)
            
            # Extract business information
            business_elements = self.driver.find_elements(By.CSS_SELECTOR, "div.Nv2PK")
            
            for idx, element in enumerate(business_elements[:max_results]):
                try:
                    # Click on the business to get details
                    element.click()
                    time.sleep(2)
                    
                    # Extract business name
                    try:
                        name = self.driver.find_element(By.CSS_SELECTOR, "h1.DUwDvf").text
                    except NoSuchElementException:
                        name = "N/A"
                    
                    # Extract rating
                    try:
                        rating = self.driver.find_element(By.CSS_SELECTOR, "span.MW4etd").text
                    except NoSuchElementException:
                        rating = "N/A"
                    
                    # Extract address
                    try:
                        address = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id='address']").text
                    except NoSuchElementException:
                        address = "N/A"
                    
                    # Extract phone
                    try:
                        phone = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id^='phone']").text
                    except NoSuchElementException:
                        phone = "N/A"
                    
                    # Extract website
                    try:
                        website = self.driver.find_element(By.CSS_SELECTOR, "a[data-item-id='authority']").get_attribute("href")
                    except NoSuchElementException:
                        website = "N/A"
                    
                    # Extract business type/category
                    try:
                        category = self.driver.find_element(By.CSS_SELECTOR, "button.DkEaL").text
                    except NoSuchElementException:
                        category = "N/A"
                    
                    business_data = {
                        "name": name,
                        "industry": category,
                        "location": address,
                        "rating": rating,
                        "phone": phone,
                        "website": website,
                        "query": query
                    }
                    
                    results.append(business_data)
                    
                except Exception as e:
                    print(f"Error extracting business {idx}: {str(e)}")
                    continue
        
        except Exception as e:
            print(f"Error during search: {str(e)}")
        
        return results
    
    def extract_leads(self, max_results_per_query=20, filter_by_icp=True):
        """
        Extract leads based on ICP profile by searching Google Maps
        
        Args:
            max_results_per_query: Maximum results to extract per search query
            filter_by_icp: Whether to filter results using ICP.matches() method
        
        Returns:
            list: List of extracted and optionally filtered leads
        """
        self.leads = []
        
        try:
            self.setup_driver(headless=False)
            
            # Generate search queries from ICP profile
            for industry in self.icp_profile.industries:
                for location in self.icp_profile.locations:
                    for role in (self.icp_profile.roles or [None]):
                        query = self.build_search_query(industry, location, role)
                        print(f"Searching: {query}")
                        
                        results = self.search_google_maps(query, max_results_per_query)
                        
                        if filter_by_icp:
                            # Filter results using ICP matching
                            filtered_results = [
                                lead for lead in results 
                                if self.icp_profile.matches(lead)
                            ]
                            self.leads.extend(filtered_results)
                            print(f"Found {len(filtered_results)} matching leads")
                        else:
                            self.leads.extend(results)
                            print(f"Found {len(results)} leads")
                        
                        time.sleep(2)  # Be respectful with requests
        
        finally:
            self.cleanup()
        
        return self.leads
    
    def save_leads(self, filename="leads.json"):
        """Save extracted leads to a JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.leads, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(self.leads)} leads to {filename}")
    
    def cleanup(self):
        """Close the browser and clean up resources"""
        if self.driver:
            self.driver.quit()
            self.driver = None