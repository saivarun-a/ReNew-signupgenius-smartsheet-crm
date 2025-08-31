# SignupGenius to Smartsheet CRM Sync

AWS Lambda automation that syncs volunteer registration data from SignupGenius to Smartsheet CRM, maintaining updated contact information and volunteer relationships.

## Features

- **Scheduled Automation**: Daily sync via AWS CloudWatch Events
- **Smart CRM Updates**: Updates existing contacts or creates new ones
- **Relationship Management**: Tracks volunteer relationships alongside other roles
- **Data Deduplication**: Handles multiple signups from same email
- **Contact Enrichment**: Updates phone numbers and emergency contacts

## Architecture

- **AWS Lambda**: Serverless Python 3.9 runtime
- **AWS CloudWatch Events**: Scheduled triggers with cron expressions
- **SignupGenius API**: Source for volunteer registration data
- **Smartsheet API**: CRM destination for contact management