
from ICPProfile import ICPProfile 
from LeadExtractor import LeadExtractor


def main():
    # Define the ICP profile for Nigerian tech startups
    icp = ICPProfile(
        name="Nigerian Tech Startups",
        industries=["Technology", "Software Development", "IT Services"],
        roles=["Software Company"],
        locations=["Lagos"],
        company_size="Small to Medium",
        keywords=["software"]
    )
    
    print(f"Starting lead extraction for: {icp.name}")
    print(f"Industries: {icp.industries}")
    print(f"Locations: {icp.locations}")
    print("-" * 50)

    extractor = LeadExtractor(icp)
    try:
        leads = extractor.extract_leads(
            max_results_per_query=2,
            filter_by_icp=True,

        )
        
        # Step 4: Display results
        print("\n" + "=" * 50)
        print(f"EXTRACTION COMPLETE!")
        print(f"Total leads found: {len(leads)}")
        print("=" * 50 + "\n")
        
        # Print first 3 leads as preview
        for idx, lead in enumerate(leads[:3], 1):
            print(f"\nLead #{idx}:")
            print(f"  Name: {lead['name']}")
            print(f"  Industry: {lead['industry']}")
            print(f"  Location: {lead['location']}")
            print(f"  Phone: {lead['phone']}")
            print(f"  Website: {lead['website']}")
            print(f"  Rating: {lead['rating']}")
        
        if len(leads) > 3:
            print(f"\n... and {len(leads) - 3} more leads")
        
        # Step 5: Save to file
        extractor.save_leads("my_leads.json")
        
    except Exception as e:
        print(f"Error during extraction: {str(e)}")
    
    finally:
        # Ensure cleanup happens
        extractor.cleanup()


if __name__ == "__main__":
    main()