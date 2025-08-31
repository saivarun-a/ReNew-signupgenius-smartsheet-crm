import requests
import json, operator
import config

# Function to retrieve Signups from SignUpGenius 
def sg_get_signups():
    sg_get_signupid_url = f"https://api.signupgenius.com/v2/k/signups/created/all/?user_key={config.sg_bearer_token}"
    sg_get_signupid_response = requests.get(sg_get_signupid_url).json()
    # print("Signup ID API Response:", json.dumps(sg_get_signupid_response, indent=4))

    if "data" not in sg_get_signupid_response:
        raise ValueError("Missing 'data' key in signup ID response.")

    signup_list = sg_get_signupid_response["data"]
    sg_signupid = None
    for item in signup_list:
        if item["title"] == config.sg_signup_title:
            sg_signupid = item["signupid"]
            break

    if sg_signupid is None:
        raise ValueError(f"Signup ID not found for title '{config.sg_signup_title}'.")

    print(f"Retrieved Signup ID: {sg_signupid}")
    sg_get_signups_url = f"https://api.signupgenius.com/v2/k/signups/report/filled/{sg_signupid}/?user_key={config.sg_bearer_token}"
    sg_get_signups_response = requests.get(sg_get_signups_url).json()
    # print("Signup Data API Response:", json.dumps(sg_get_signups_response, indent=4))

    if "data" not in sg_get_signups_response or "signup" not in sg_get_signups_response["data"]:
        raise ValueError("Unexpected API response format. 'signup' key missing.")

    return sg_get_signups_response["data"]["signup"]

def ss_get_rows(sheetid):
    ss_rows_url = f"https://api.smartsheet.com/2.0/sheets/{sheetid}"
    ss_rows_response = requests.get(ss_rows_url, headers=config.ss_header)
    return ss_rows_response.json()

def ss_get_col_ids(sheetid):
    url = f"https://api.smartsheet.com/2.0/sheets/{sheetid}/columns"
    response = requests.get(url, headers=config.ss_header).json()
    columns = config.ss_colnames
    return {key: [col['id'] for col in response['data'] if col['title'] == columns[key]][0] for key in columns}

def crm_update(signup_data):
    sheet_list_url = "https://api.smartsheet.com/2.0/sheets"
    sheet_list_response = requests.get(sheet_list_url, headers=config.ss_header).json()
    sheet_id = [s['id'] for s in sheet_list_response['data'] if s['name'] == config.ss_crm_sheetname][0]
    col_ids = ss_get_col_ids(sheet_id)
    sheet_data = ss_get_rows(sheet_id)

    email_to_row = {}
    for row in sheet_data['rows']:
        for cell in row['cells']:
            if cell['columnId'] == col_ids['email']:
                email_to_row[cell.get('value', '').lower()] = row['id']

    updates, additions = [], []

    # ❗ Deduplicate signup_data based on email (keep latest entry)
    deduped_entries = {}
    for entry in signup_data:
        email = entry.get('email', '').lower()
        if email:
            deduped_entries[email] = entry
    email_present = ""
    email_notpresent = ""
    for email, entry in deduped_entries.items():
        phone = ''.join(filter(str.isdigit, entry.get('phone', '')))
        item_id = entry['itemmemberid']
        customfields = {f['customfieldid']: f['value'] for f in entry.get('customfields', [])}

        icename = customfields.get(5637794, '')
        icephone = customfields.get(5637791, '')
        experience = customfields.get(5620819, '')
        # No longer need skills as we are getting this directly from SS using a formula
        # skills = customfields.get(5476010, '')

        # print(f"Processing: {email}")
        # print(f"  Skills: {skills}")
        # print(f"  Experience Level: {experience}")

        base_cells = [
            {"columnId": col_ids['lastname'], "value": entry.get('lastname', '')},
            {"columnId": col_ids['firstname'], "value": entry.get('firstname', '')},
            {"columnId": col_ids['phonenumber'], "value": phone},
            {"columnId": col_ids['icename'], "value": icename},
            {"columnId": col_ids['icephone'], "value": icephone},
            {"columnId": col_ids['experience_level'], "value": experience},
            #No longer need skills as we are getting this directly from SS using a formula
            #{"columnId": col_ids['skills'], "value": skills},
        ]

        
        if email in email_to_row:
            email_present += email + "\n"
            row_id = email_to_row[email]
            row = next(r for r in sheet_data['rows'] if r['id'] == row_id)
            relationship_cell = next((c for c in row['cells'] if c['columnId'] == col_ids['relationship']), {})
            current_val = relationship_cell.get('value', '')
            relationship = "Volunteer" if not current_val else current_val if "Volunteer" in current_val else f"Volunteer, {current_val}"
            relationship = relationship.replace(", ", "\n")

            updates.append({
                "id": row_id,
                "cells": base_cells + [{"columnId": col_ids['relationship'], "value": relationship}]
            })
        else:
            email_notpresent += email + "\n"
            additions.append({
                "toTop": True,
                "cells": base_cells + [
                    {"columnId": col_ids['email'], "value": email},
                    {"columnId": col_ids['relationship'], "value": "Volunteer"}
                ]
            })
    print(f"******** Email's that are present ********\n{email_present}")
    print(f"******** Email's that are NOT present ********\n{email_notpresent}")
    url = f"https://api.smartsheet.com/2.0/sheets/{sheet_id}/rows"
    if updates:
        # print(updates)
        update_response = requests.put(url, json=updates, headers=config.ss_header)
        print("Update Status:", update_response.json().get("message"))
    if additions:
        # print(additions)
        add_response = requests.post(url, json=additions, headers=config.ss_header)
        print("Add Status:", add_response.json().get("message"))

def lambda_handler(event, context):
    print("Started")
    signup_data = sg_get_signups()
    crm_update(signup_data)
    print("Ended")
    return {'statusCode': 200}
