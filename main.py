import dns.resolver
import pandas as pd
import time
import os

def verify_domain_mx(email):
    # Basic syntax check
    if not isinstance(email, str) or '@' not in email:
        return "INVALID SYNTAX"

    # Handle multiple emails in one string (e.g., "board@..., info@...")
    if ',' in email:
        email = email.split(',')[0].strip()

    try:
        domain = email.split('@')[1]
    except IndexError:
        return "INVALID SYNTAX"

    try:
        # Check if the domain has Mail Exchange (MX) records configured
        records = dns.resolver.resolve(domain, 'MX')
        
        # If we find records, the domain is valid and set up for email
        if records:
            return "VALID DOMAIN (Accepts Mail)"
            
    except dns.resolver.NoAnswer:
        return "INVALID (No mail server found for domain)"
    except dns.resolver.NXDOMAIN:
        return "INVALID (Domain does not exist)"
    except dns.resolver.Timeout:
        return "ERROR (DNS Lookup Timed Out)"
    except Exception as e:
        return f"ERROR ({str(e)})"

# --- Main Execution ---
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    excel_filename = "Charity_Organization_Contacts.xlsx"
    file_path = os.path.join(current_dir, excel_filename)
    
    print(f"Looking for Excel file at: {file_path}")
    
    if not os.path.exists(file_path):
        print(f"\n❌ ERROR: Could not find '{excel_filename}'.")
    else:
        try:
            print("\n✅ Excel file found! Starting Domain validation...\n")
            df = pd.read_excel(file_path, sheet_name="Contacts")
            
            if 'Email Address' not in df.columns:
                print("❌ ERROR: Could not find an 'Email Address' column.")
            else:
                emails_to_check = df['Email Address'].dropna().tolist()
                results = []
                
                print(f"Checking domains for {len(emails_to_check)} emails...")
                print("-" * 65)
                
                for email in emails_to_check:
                    print(f"Checking {email:<40}", end=" ")
                    status = verify_domain_mx(email)
                    print(f"[{status}]")
                    
                    results.append({"Email": email, "Status": status})
                    # Much shorter sleep needed since DNS lookups don't trigger spam filters as easily
                    time.sleep(0.1) 
                    
                print("-" * 65)
                print("\nVerification Complete!")
                
                results_path = os.path.join(current_dir, "Email_Domain_Results.csv")
                results_df = pd.DataFrame(results)
                results_df.to_csv(results_path, index=False)
                print(f"✅ Saved results to: {results_path}")

        except Exception as e:
            print(f"\n❌ An error occurred: {e}")