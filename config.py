sg_bearer_token = "your_signupgenius_token_here" # Provided by SignupGenius

sg_signup_title =  "your_signupgenius_title" # Defined inside SignupGenius

ss_bearer_token = "your_smartsheet_token_here" # Provided by Smartsheets

ss_crm_sheetname = "your_smartsheet_title"

ss_header = {
        "Authorization" : f"Bearer {ss_bearer_token}",
        "Content-Type": "application/json"
    }

# --- Column Mapping ---
# Mapping: Variable Names in Python (left) → Matching column header in Smartsheet form (right)
ss_colnames = {
    "lastname": "Last Name",
    "firstname": "First Name",
    "phonenumber": "Mobile Phone Number",
    "email": "Email",
    "relationship": "Relationship",
    "icename": "ICE Name",
    "icephone": "ICE Phone",
    "experience_level": "Experience Level"
    # "skills": "Volunteer Skills"
}
