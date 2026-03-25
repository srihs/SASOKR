# OKR Dashboard Management Commands

## seed_data

Seeds initial data for the sasokr OKR project with realistic examples for SAS Sports, a sports equipment company.

### What it creates:

1. **Fiscal Years**: 2025 and 2026
2. **Cycles**: Q1-Q4 for each fiscal year, with Q1 2026 set as active
3. **Departments**:
   - Sales
   - Production
   - Finance
   - Demand Planning
   - Front End
   - IT
   - Retail
   - SAS Creative

4. **Company OKRs** (3 sample OKRs for active cycle):
   - Achieve $50M Revenue with 15% Growth
   - Launch 3 New Product Lines Successfully
   - Improve Customer Satisfaction to 90% NPS

5. **Department OKRs** (7 sample OKRs linked to Company OKRs):
   - Sales, Retail, and Front End OKRs for revenue growth
   - Production and SAS Creative OKRs for new product launches
   - Front End and IT OKRs for customer satisfaction

6. **Key Results** (14 sample KRs with various measurement types):
   - Numeric metrics (customers, revenue, stores, etc.)
   - Percentage metrics (conversion rates, uptime, etc.)
   - Boolean milestones (product launches)

7. **Initiatives** (15 sample initiatives with budgets):
   - Sales campaigns and trade shows
   - Store openings and staff hiring
   - E-commerce optimizations
   - Product development
   - Marketing campaigns
   - Technical improvements

### Usage:

```bash
# Run the command
python manage.py seed_data

# Or with verbosity
python manage.py seed_data -v 2
```

### Features:

- **Idempotent**: Safe to run multiple times - checks if data exists before creating
- **Realistic Data**: Uses sports equipment industry examples
- **Progress Tracking**: Includes realistic progress values for all OKRs and Key Results
- **Complete Hierarchy**: Company OKRs → Department OKRs → Key Results → Initiatives
- **Auto-calculates Progress**: Key Results automatically calculate progress based on current/target values

### Admin User:

The command creates an admin user if it doesn't exist:
- **Username**: admin
- **Email**: admin@sassports.com
- **Password**: admin123
- **Role**: Admin

**Note**: Change the admin password after first login for security!

### After Running:

1. Log in to Django admin at `/admin/`
2. Explore the hierarchical OKR structure
3. Update progress values to see cascading updates
4. Add your own OKRs, Key Results, and Initiatives
