# SAS Sports OKR Dashboard - User Workflows

## Step-by-Step User Journeys for All Major Features

This document provides detailed, click-by-click workflows for every major user interaction in the OKR Dashboard system.

## Table of Contents

- [Authentication & Navigation](#authentication--navigation)
- [Viewing OKR Hierarchy](#viewing-okr-hierarchy)
- [Creating New OKRs](#creating-new-okrs)
- [Updating Status (Individual)](#updating-status-individual)
- [Bulk Status Update](#bulk-status-update)
- [Viewing Audit Log](#viewing-audit-log)
- [Exporting Audit Log to CSV](#exporting-audit-log-to-csv)
- [Viewing Live Margin Dashboard](#viewing-live-margin-dashboard)
- [Syncing Cin7 Data](#syncing-cin7-data)
- [Viewing Stock Clearance Calendar](#viewing-stock-clearance-calendar)
- [Syncing Monday.com Data](#syncing-mondaycom-data)
- [Receiving Weekly Status Report](#receiving-weekly-status-report)

## 1\. Authentication & Navigation

### First-Time Login

**User:** Any user (Admin, Department Lead, Viewer)

**Steps:**

- User opens OKR Dashboard URL: <https://okr-dashboard.sassports.co.nz>
- System checks authentication status
- If not logged in, system redirects to Manus OAuth login page
- User clicks "Login with Manus"
- User enters Manus credentials (email + password)
- Manus OAuth authenticates and redirects back to OKR Dashboard
- System creates session cookie
- User lands on Home page (/)

**Result:** User is authenticated and sees Home dashboard

### Navigation Between Pages

**User:** Any authenticated user

**Steps:**

- User sees sidebar navigation on left side
- Sidebar shows menu items:
  - 🏠 Home
  - 📊 KPI Cascade
  - 🏢 Departments (expandable)
    - Sales
    - Production
    - Finance
    - Demand Planning
    - Front End
    - IT
    - Retail
    - SAS Creative
  - 📋 Audit Log (admin only)
  - 💰 Margin Dashboard
  - 📦 Stock Clearance
- User clicks any menu item
- System navigates to selected page
- Breadcrumbs update at top of page
- Page content loads

**Result:** User navigates to desired page

## 2\. Viewing OKR Hierarchy

### View KPI Cascade

**User:** Any authenticated user

**Steps:**

- User clicks "KPI Cascade" in sidebar
- System navigates to /kpi-cascade
- Page loads with filters at top:
  - Department dropdown (default: "All Departments")
  - Status dropdown (default: "All Statuses")
  - Fiscal Year dropdown (default: current year "FY2027")
- Below filters, system displays hierarchical tree:

📌 Company OKR 1: Achieve 10% Sales Growth

├─ 🏢 Sales Dept OKR 1.1: Increase B2B sales by 15%

│ ├─ 🎯 KR 1.1.1: Secure 50 new school accounts

│ │ └─ ⚡ Initiative: 4 Farmer Reps Strategy

│ └─ 🎯 KR 1.1.2: Increase average order value by 20%

└─ 🏢 Retail Dept OKR 1.2: Grow retail revenue by 8%

└─ 🎯 KR 1.2.1: Launch Team Tees in all 12 stores

- Each item shows:
  - Icon (based on type)
  - Title
  - Progress bar with percentage
  - Status badge (color-coded: green/orange/red/gray)
  - Owner name
- User can click expand/collapse arrows to show/hide children
- User can hover over progress bar to see tooltip: "45 of 100 (45%)"

**Result:** User sees complete OKR hierarchy with visual progress indicators

### Filter KPI Cascade

**User:** Any authenticated user

**Steps:**

- User is on KPI Cascade page
- User clicks "Department" dropdown
- Dropdown shows options:
  - All Departments
  - Sales
  - Production
  - Finance
  - (etc.)
- User selects "Sales"
- System filters tree to show only:
  - Company OKRs that have Sales department children
  - Sales Department OKRs
  - Key Results under Sales OKRs
  - Initiatives under Sales Key Results
- Other departments' items are hidden
- User can combine with Status filter:
  - Clicks "Status" dropdown
  - Selects "At Risk"
  - System further filters to show only at-risk items in Sales department

**Result:** User sees filtered view of OKR hierarchy

## 3\. Creating New OKRs

### Create Company OKR

**User:** Admin only

**Steps:**

- User is on Home page or KPI Cascade page
- User clicks "+ New Company OKR" button (top right)
- System opens modal dialog: "Create Company OKR"
- Modal shows form fields:
  - **Title** (text input, required)
  - **Description** (textarea, optional)
  - **Owner** (text input, optional)
  - **Target Completion Date** (date picker, optional)
  - **Fiscal Year** (dropdown: FY2027, FY2028, etc.)
- User fills in:
  - Title: "Achieve 10% Sales Growth"
  - Description: "Increase total revenue from \$16M to \$17.6M"
  - Owner: "Haritha (CEO)"
  - Target Date: 2027-06-30
  - Fiscal Year: FY2027
- User clicks "Create" button
- System validates:
  - Title is not empty ✓
  - Date is valid format ✓
- System sends tRPC mutation: companyOkr.create
- Backend creates record in database
- System closes modal
- System shows success toast: "Company OKR created successfully"
- System refreshes page to show new OKR
- New OKR appears at top of KPI Cascade with:
  - Progress: 0%
  - Status: Not Started (gray badge)

**Result:** New Company OKR is created and visible

### Create Department OKR

**User:** Admin or Department Lead (for their own department)

**Steps:**

- User is on KPI Cascade or Department Detail page
- User clicks "+ New Department OKR" button
- System opens modal: "Create Department OKR"
- Modal shows form fields:
  - **Parent Company OKR** (dropdown, required)
  - **Department** (dropdown, required)
  - **Title** (text input, required)
  - **Description** (textarea, optional)
  - **Owner** (text input, optional)
  - **Target Completion Date** (date picker, optional)
- User fills in:
  - Parent: "Achieve 10% Sales Growth"
  - Department: "Sales"
  - Title: "Increase B2B sales by 15%"
  - Description: "Focus on school accounts with 4 Farmer Reps strategy"
  - Owner: "Rhi (Sales Manager)"
  - Target Date: 2027-06-30
- User clicks "Create"
- System validates:
  - Parent OKR selected ✓
  - Department selected ✓
  - Title not empty ✓
  - If user is Department Lead, department matches their department ✓
- System sends: departmentOkr.create
- Backend creates record
- System closes modal, shows success toast
- New Department OKR appears under selected Company OKR in hierarchy

**Result:** New Department OKR is created and linked to parent

### Create Key Result

**User:** Admin or Department Lead

**Steps:**

- User is on Department Detail page or KPI Cascade
- User expands a Department OKR
- User clicks "+ New Key Result" button next to that OKR
- System opens modal: "Create Key Result"
- Modal shows form fields:
  - **Parent Department OKR** (pre-filled, read-only)
  - **Title** (text input, required)
  - **Description** (textarea, optional)
  - **Target Value** (number input, required)
  - **Current Value** (number input, default: 0)
  - **Unit** (text input, e.g., "\$", "accounts", "%")
  - **Owner** (text input, optional)
- User fills in:
  - Title: "Secure 50 new school accounts"
  - Description: "Target schools in Auckland, Wellington, Christchurch regions"
  - Target Value: 50
  - Current Value: 0
  - Unit: "accounts"
  - Owner: "Dil (Sales Rep)"
- User clicks "Create"
- System validates:
  - Title not empty ✓
  - Target value > 0 ✓
  - Current value >= 0 ✓
- System calculates initial progress: (0 / 50) × 100 = 0%
- System sets initial status: "not_started" (because progress = 0%)
- System sends: keyResult.create
- Backend creates record
- System closes modal, shows success toast
- New Key Result appears under parent Department OKR

**Result:** New Key Result is created with 0% progress

### Create Initiative

**User:** Admin or Department Lead

**Steps:**

- User is on Department Detail page
- User expands a Key Result
- User clicks "+ New Initiative" button
- System opens modal: "Create Initiative"
- Modal shows form fields:
  - **Parent Key Result** (pre-filled, read-only)
  - **Title** (text input, required)
  - **Description** (textarea, optional)
  - **Owner** (text input, optional)
  - **Start Date** (date picker, optional)
  - **End Date** (date picker, optional)
  - **Budget** (number input, optional)
- User fills in:
  - Title: "4 Farmer Reps Strategy - Auckland Region"
  - Description: "Deploy 4 sales reps to focus on existing school accounts"
  - Owner: "Dil"
  - Start Date: 2027-02-01
  - End Date: 2027-06-30
  - Budget: 50000
- User clicks "Create"
- System validates:
  - Title not empty ✓
  - End date >= Start date ✓
- System sets initial progress: 0%, status: "not_started"
- System sends: initiative.create
- Backend creates record
- System closes modal, shows success toast
- New Initiative appears under parent Key Result

**Result:** New Initiative is created and linked to Key Result

## 4\. Updating Status (Individual)

### Update Status for Single Item

**User:** Admin or Department Lead (for their department's items)

**Steps:**

- User is on KPI Cascade or Department Detail page
- User sees a Department OKR: "Increase B2B sales by 15%"
  - Current status: "Behind" (red badge)
  - Progress: 45%
- User clicks on the status badge or clicks "Edit" button
- System opens inline editor or modal with:
  - **Current Status:** Behind
  - **Progress:** 45%
  - **Status Dropdown:** \[Not Started, On Track, At Risk, Behind, Completed\]
  - **Notes** (textarea, optional)
- User wants to override status because they're confident they'll catch up
- User selects "On Track" from dropdown
- User enters notes: "Team is ahead of schedule despite low progress. Expecting large orders in Q2."
- User clicks "Update Status"
- System validates:
  - Progress is 45% (not 0%) ✓
  - Status change is allowed ✓
- System sends: departmentOkr.updateStatus({ id, newStatus: 'on_track', notes })
- Backend:
  - Updates status in database
  - Logs to audit trail:

entity_type: department_okr

entity_id: 123

entity_title: "Increase B2B sales by 15%"

old_status: behind

new_status: on_track

changed_by: user.id

changed_by_name: "Rhi"

changed_at: 2027-02-14 10:30:00

notes: "Team is ahead of schedule..."

- System closes editor
- System shows success toast: "Status updated to On Track"
- Status badge updates to green "On Track"
- Audit log gains new entry

**Result:** Status is updated and logged to audit trail

### Attempt Invalid Status Update

**User:** Admin or Department Lead

**Steps:**

- User sees a Key Result: "Secure 50 new school accounts"
  - Progress: 0%
  - Status: "Not Started"
- User clicks Edit
- User tries to change status to "Behind"
- User clicks "Update Status"
- System validates:
  - Progress is 0%
  - New status is "behind"
  - **Validation fails:** Cannot set behind/at_risk when progress is 0%
- System shows error message (red banner):
  - "❌ Cannot set status to 'Behind' when progress is 0%. Please use 'Not Started' instead."
- Status dropdown resets to "Not Started"
- User must either:
  - Update progress first (increase current value)
  - OR keep status as "Not Started"

**Result:** Invalid status update is prevented with clear error message

## 5\. Bulk Status Update

### Bulk Update Department OKRs (Admin)

**User:** Admin only

**Steps:**

- User navigates to KPI Cascade page (/kpi-cascade)
- User sees list of Department OKRs in table format
- Each row has a checkbox on the left
- User wants to update status for 5 OKRs that are behind schedule
- User clicks checkboxes for:
  - ☑ Sales OKR 1.1: Increase B2B sales by 15%
  - ☑ Retail OKR 1.2: Grow retail revenue by 8%
  - ☑ Finance OKR 2.1: Improve gross margin to 60%
  - ☑ Demand Planning OKR 2.1: Clear \$2M excess stock
  - ☑ IT OKR 3.1: Launch live margin dashboard
- System shows bulk update controls appear at top of table:
  - "5 items selected"
  - Status dropdown (default: "Select status...")
  - "Apply" button (disabled until status selected)
  - "Clear Selection" link
- User clicks Status dropdown
- Dropdown shows options:
  - Not Started
  - On Track
  - At Risk
  - Behind
  - Completed
- User selects "At Risk"
- "Apply" button becomes enabled (blue)
- User clicks "Apply" button
- System opens confirmation modal:
  - "Update Status for 5 Items?"
  - "You are about to change the status of 5 Department OKRs to 'At Risk'."
  - List of items to be updated (with current status shown)
  - Notes field (optional): "Reason for bulk update..."
  - "Cancel" and "Confirm" buttons
- User enters notes: "Q1 review - all items need attention"
- User clicks "Confirm"
- System validates each item:
  - Sales OKR (progress: 45%, status: behind → at_risk) ✓
  - Retail OKR (progress: 38%, status: behind → at_risk) ✓
  - Finance OKR (progress: 27%, status: behind → at_risk) ✓
  - Demand Planning OKR (progress: 0%, status: not_started → at_risk) ❌ **FAILS**
  - IT OKR (progress: 85%, status: on_track → at_risk) ✓
- System shows validation error modal:
  - "⚠️ 1 item could not be updated"
  - "Demand Planning OKR 2.1: Cannot set status to 'At Risk' when progress is 0%"
  - "4 items will be updated. Continue?"
  - "Cancel" and "Continue" buttons
- User clicks "Continue"
- System sends: departmentOkr.bulkUpdateStatus({ ids: \[1,2,3,5\], newStatus: 'at_risk', notes })
- Backend processes each item:
  - Updates status in database
  - Logs each to audit trail separately
  - Sends email notification to owner:

Subject: Bulk Status Update - 4 Department OKRs

The following items were updated to "At Risk":

\- Sales OKR 1.1: Increase B2B sales by 15%

\- Retail OKR 1.2: Grow retail revenue by 8%

\- Finance OKR 2.1: Improve gross margin to 60%

\- IT OKR 3.1: Launch live margin dashboard

Updated by: Haritha (CEO)

Reason: Q1 review - all items need attention

- System closes modal
- System shows success toast: "4 items updated successfully. 1 item skipped due to validation error."
- Status badges update to orange "At Risk" for 4 items
- Checkboxes are cleared
- Bulk update controls disappear

**Result:** 4 items updated, 1 skipped, all logged, email sent

### Bulk Update from Department Detail Page

**User:** Admin only

**Steps:**

- User navigates to Department Detail page: /department/Sales
- Page shows three sections:
  - **Department OKRs** (table with checkboxes)
  - **Key Results** (table with checkboxes)
  - **Initiatives** (table with checkboxes)
- Each section has its own bulk update controls
- User wants to bulk update Key Results
- User scrolls to "Key Results" section
- User selects 3 Key Results:
  - ☑ KR 1.1.1: Secure 50 new school accounts
  - ☑ KR 1.1.2: Increase average order value by 20%
  - ☑ KR 1.2.1: Launch Team Tees in all 12 stores
- Bulk update controls appear above Key Results table:
  - "3 Key Results selected"
  - Status dropdown
  - "Apply" button
- User selects "Completed" from dropdown
- User clicks "Apply"
- System validates:
  - KR 1.1.1 (progress: 100%) ✓
  - KR 1.1.2 (progress: 95%) ✓ (can mark completed even if <100%)
  - KR 1.2.1 (progress: 100%) ✓
- System sends: keyResult.bulkUpdateStatus({ ids: \[...\], newStatus: 'completed' })
- Backend updates all 3, logs to audit trail
- System shows success toast: "3 Key Results marked as Completed"
- Status badges turn green "Completed"

**Result:** Bulk update works independently for each entity type on Department Detail page

## 6\. Viewing Audit Log

### Access Audit Log Page

**User:** Admin only

**Steps:**

- User clicks "Audit Log" in sidebar
- System checks user role
- If user is not admin:
  - System shows "Access Denied" page
  - "You don't have permission to view the audit log. Contact an administrator."
- If user is admin:
  - System navigates to /audit-log
  - Page loads with:
    - **Filters panel** (top)
    - **Results table** (below)
    - **Export button** (top right)

**Result:** Admin sees audit log page

### Filter Audit Log by Date Range

**User:** Admin

**Steps:**

- User is on Audit Log page
- Filters panel shows:
  - Search input (placeholder: "Search entity titles, users...")
  - Date Range: Start Date | End Date
  - Entity Type dropdown (default: "All Types")
  - User dropdown (default: "All Users")
  - Old Status dropdown (default: "Any")
  - New Status dropdown (default: "Any")
  - "Clear Filters" button
- User wants to see changes from last month
- User clicks "Start Date" field
- Date picker opens
- User selects: 2027-01-01
- User clicks "End Date" field
- User selects: 2027-01-31
- System immediately filters results (client-side, no page reload)
- Results table updates to show only entries between Jan 1-31
- Results count updates: "Showing 47 results"

**Result:** Audit log filtered to January 2027

### Filter by Entity Type and User

**User:** Admin

**Steps:**

- User has date range filter active (Jan 1-31)
- User clicks "Entity Type" dropdown
- Dropdown shows:
  - All Types
  - Company OKR
  - Department OKR
  - Key Result
  - Initiative
- User selects "Department OKR"
- Results filter to show only Department OKR status changes
- Results count: "Showing 23 results"
- User clicks "User" dropdown
- Dropdown populates from audit log data:
  - All Users
  - Haritha (CEO)
  - Rhi (Sales Manager)
  - Bhasura (Production Manager)
  - (etc.)
- User selects "Haritha (CEO)"
- Results filter to show only changes made by Haritha
- Results count: "Showing 8 results"
- Table shows 8 Department OKR status changes made by Haritha in January

**Result:** Audit log filtered by type and user

### Search Audit Log

**User:** Admin

**Steps:**

- User has filters active (Jan 2027, Department OKRs, Haritha)
- User wants to find specific OKR about "margin"
- User clicks search input field
- User types: "margin"
- System performs real-time search (client-side) across:
  - Entity titles
  - User names
  - User emails
- Results filter to show only entries containing "margin"
- Results count: "Showing 2 results"
- Table shows:
  - Finance OKR 2.1: Improve gross margin to 60% (changed by Haritha)
  - Finance OKR 2.2: Launch live margin dashboard (changed by Haritha)

**Result:** Search narrows results to relevant entries

### Clear Filters

**User:** Admin

**Steps:**

- User has multiple filters active:
  - Search: "margin"
  - Date: Jan 1-31
  - Entity Type: Department OKR
  - User: Haritha
- User wants to reset and see all results
- User clicks "Clear Filters" button
- System resets all filters:
  - Search input clears
  - Date fields clear
  - Dropdowns reset to "All Types" / "All Users"
- Results table updates to show all audit log entries
- Results count: "Showing 342 results"

**Result:** All filters cleared, full audit log visible

## 7\. Exporting Audit Log to CSV

### Export Filtered Results

**User:** Admin

**Steps:**

- User is on Audit Log page
- User has filters active:
  - Date: Feb 1-14, 2027
  - Entity Type: All
  - User: All
- Results show: "Showing 89 results"
- User wants to export these results for reporting
- User clicks "Export to CSV (89 items)" button (top right)
- System generates CSV file with columns:
  - Timestamp
  - Entity Type
  - Entity Title
  - Old Status
  - New Status
  - Changed By (Name)
  - Changed By (Email)
  - Notes
- System creates filename: okr_audit_log_2027-02-14.csv
- Browser downloads file automatically
- User opens CSV in Excel/Google Sheets
- CSV contains 89 rows (plus header row) with all filtered data

**Result:** Audit log exported to CSV with active filters applied

### Export All Results

**User:** Admin

**Steps:**

- User is on Audit Log page
- User has no filters active
- Results show: "Showing 342 results"
- User clicks "Export to CSV (342 items)"
- System generates CSV with all 342 audit log entries
- File downloads: okr_audit_log_2027-02-14.csv

**Result:** Complete audit log exported

## 8\. Viewing Live Margin Dashboard

### Access Margin Dashboard

**User:** Any authenticated user

**Steps:**

- User clicks "Margin Dashboard" in sidebar
- System navigates to /margin-dashboard
- Page loads with loading spinner: "Loading margin data..."
- System fetches data via tRPC: margin.getBlendedMargin(), margin.getMarginTrend(), etc.
- Page displays:
  - **Header Metrics** (top)
  - **Charts** (middle)
  - **Data Table** (bottom)
  - **Last Sync** timestamp (top right)

**Result:** User sees margin dashboard

### View Header Metrics

**User:** Any authenticated user

**Steps:**

- User is on Margin Dashboard
- Header shows three large metric cards:
- **Card 1: Current Blended Margin**
  - Large number: 54.2%
  - Subtitle: "Gross Margin"
  - Trend indicator: ↑ +2.2% from baseline
- **Card 2: Target**
  - Large number: 60%
  - Subtitle: "FY2027 Goal"
  - Progress bar: 27.5% complete
- **Card 3: Progress**
  - Large number: 2.2 / 8.0
  - Subtitle: "Percentage Points Achieved"
  - Status: "On Track" (green badge)
- User understands:
  - Started at 52% baseline
  - Currently at 54.2%
  - Need to reach 60%
  - Have achieved 2.2 of 8 percentage points needed (27.5% progress)

**Result:** User sees high-level margin progress

### View Margin Trend Chart

**User:** Any authenticated user

**Steps:**

- User scrolls down to Charts section
- First chart: "Margin Trend (Last 12 Months)"
- Chart type: Line chart
- X-axis: Months (Feb 2026 - Jan 2027)
- Y-axis: Margin % (0-100%)
- Line shows:
  - Feb 2026: 52.0%
  - Mar 2026: 52.3%
  - Apr 2026: 52.8%
  - ...
  - Jan 2027: 54.2%
- Horizontal red line at 60% (target)
- User can hover over data points to see exact values
- Tooltip shows: "Jan 2027: 54.2% margin"

**Result:** User sees month-over-month margin improvement trend

### View Customer-Level Margins

**User:** Any authenticated user

**Steps:**

- User scrolls to "Top 20 Customers by Margin" chart
- Chart type: Horizontal bar chart
- Y-axis: Customer names
- X-axis: Margin %
- Bars are color-coded:
  - Green: >60% margin (excellent)
  - Yellow: 40-60% margin (good)
  - Orange: 20-40% margin (low)
  - Red: <20% margin (poor)
- Chart shows:
  - Auckland Grammar: 68% (green)
  - Wellington College: 62% (green)
  - North Shore Schools: 58% (yellow)
  - Christchurch High: 45% (yellow)
  - ...
  - School X: 18% (red)
- User identifies:
  - Best customers: Auckland Grammar, Wellington College (focus on retention)
  - Worst customers: School X (renegotiate pricing or reduce discounts)

**Result:** User sees which customers are most/least profitable

### View Product-Level Margins

**User:** Any authenticated user

**Steps:**

- User scrolls to "Top 20 Products by Margin" chart
- Similar bar chart showing product margins
- User sees:
  - Team Tees DTF Printing: 72% (green) - highest margin
  - Custom Rugby Jerseys: 58% (yellow)
  - Winter Jackets: 42% (yellow)
  - Promotional T-Shirts: 15% (red) - lowest margin
- User identifies:
  - Push Team Tees harder (highest margin product)
  - Review pricing on Promotional T-Shirts (negative or very low margin)

**Result:** User sees which products are most/least profitable

### View Margin Data Table

**User:** Any authenticated user

**Steps:**

- User scrolls to bottom: "Recent Transactions" table
- Table shows columns:
  - Date
  - Customer
  - Product
  - Revenue
  - COGS
  - Gross Margin (\$)
  - Margin %
- Table shows last 100 transactions (paginated)
- User can:
  - Sort by any column (click header)
  - Filter by date range (date picker above table)
  - Filter by customer (dropdown)
  - Filter by product (dropdown)
- User clicks "Margin %" header to sort descending
- Table reorders to show highest margin transactions first
- User sees: Team Tees orders consistently have 70%+ margins

**Result:** User can drill down into transaction-level margin data

## 9\. Syncing Cin7 Data

### Automatic Daily Sync

**User:** System (automated)

**Steps:**

- Cron job triggers at 2:00 AM NZT
- System calls: syncCin7MarginData()
- Function executes:
  - Get Cin7 client with credentials from env
  - Calculate yesterday's date
  - Call Cin7 API: GET /SaleList?ModifiedSince=yesterday
  - Receive sales data (revenue, COGS, customer, product)
  - Transform each sale to margin data records
  - Insert into margin_data table
  - Recalculate blended margin
  - Update Finance OKR 2.1 progress
- If successful:
  - Log: "\[Cin7 Sync\] Successfully synced 47 sales records"
  - Update last_sync timestamp
- If error:
  - Log error: "\[Cin7 Sync\] Error: Connection timeout"
  - Send notification to admin
  - Skip sync, will retry tomorrow

**Result:** Margin data syncs automatically every night

### Manual Sync (Admin)

**User:** Admin

**Steps:**

- User is on Margin Dashboard
- User sees "Last Sync: 2 hours ago" (top right)
- User wants to sync immediately (not wait for 2 AM)
- User clicks "Sync Now" button (admin only, next to timestamp)
- System shows confirmation modal:
  - "Sync Cin7 Data Now?"
  - "This will fetch the latest sales data from Cin7 and update margin calculations."
  - "Last sync was 2 hours ago."
  - "Cancel" and "Sync Now" buttons
- User clicks "Sync Now"
- System shows loading spinner on button: "Syncing..."
- System sends: margin.syncCin7Data()
- Backend:
  - Calls Cin7 API
  - Fetches sales from last 24 hours
  - Transforms and inserts data
  - Recalculates margins
  - Updates OKR progress
- System shows success toast: "Cin7 data synced successfully. 12 new records added."
- "Last Sync" timestamp updates: "Last Sync: Just now"
- Charts and metrics refresh with new data

**Result:** Manual sync completes and dashboard updates

### Sync Error Handling

**User:** Admin (manual sync)

**Steps:**

- User clicks "Sync Now"
- System attempts to call Cin7 API
- Cin7 API returns error: 401 Unauthorized (invalid credentials)
- Backend catches error
- System shows error toast (red):
  - "❌ Sync failed: Invalid Cin7 credentials"
  - "Please check your CIN7_ACCOUNT_ID and CIN7_API_KEY in settings."
- "Last Sync" timestamp unchanged
- User must:
  - Contact IT to verify Cin7 credentials
  - Or go to Settings to update credentials

**Result:** Sync error is shown with actionable message

## 10\. Viewing Stock Clearance Calendar

### Access Stock Clearance Calendar

**User:** Any authenticated user

**Steps:**

- User clicks "Stock Clearance" in sidebar
- System navigates to /stock-clearance
- Page loads with loading spinner
- System fetches: stockClearance.getSummary(), stockClearance.getEvents()
- Page displays:
  - **Header Metrics** (top)
  - **Department Breakdown** (cards)
  - **Calendar View** (middle)
  - **Events Table** (bottom)
  - **Last Sync** timestamp (top right)

**Result:** User sees stock clearance dashboard

### View Progress Metrics

**User:** Any authenticated user

**Steps:**

- User is on Stock Clearance Calendar
- Header shows large metric card:
- **Total Progress**
  - Progress bar: 62.3% (green/orange gradient)
  - Text: "\$1,245,000 / \$2,000,000"
  - Subtitle: "Stock Clearance Target"
  - Status: "On Track" (green badge)
- Below header, three department cards:
- **Sales B2B**
  - Progress: 85% (\$850K / \$1M)
  - Status: "On Track" (green)
  - 8 events
- **Retail**
  - Progress: 40% (\$280K / \$700K)
  - Status: "Behind" (red)
  - 5 events
- **Demand Planning**
  - Progress: 38% (\$115K / \$300K)
  - Status: "Behind" (red)
  - 3 events
- User quickly identifies:
  - Sales is performing well (85%)
  - Retail and Demand Planning need attention (40%, 38%)

**Result:** User sees high-level clearance progress by department

### View Calendar

**User:** Any authenticated user

**Steps:**

- User scrolls to Calendar View section
- Calendar shows current month (February 2027)
- Events appear as colored blocks on dates:
  - Blue: Sales B2B events
  - Green: Retail events
  - Orange: Demand Planning events
- User sees:
  - Feb 1-28: "Auckland Schools Winter Clearance" (blue, spans 28 days)
  - Feb 15-22: "Queen Street Store Flash Sale" (green, spans 8 days)
  - Feb 20-21: Overlap warning icon (two events on same dates)
- User clicks on "Queen Street Store Flash Sale" event
- Popup shows event details:
  - Title: Queen Street Store Flash Sale
  - Department: Retail
  - Type: Retail Store Event
  - Target: \$80,000
  - Actual: \$0 (not started)
  - Progress: 0%
  - Start: Feb 15, 2027
  - End: Feb 22, 2027
  - Status: Planned
  - Store: Queen Street, Auckland
  - Notes: "Focus on winter stock clearance"
- User clicks "Close" or clicks outside popup

**Result:** User sees visual calendar of clearance events

### Detect Scheduling Conflicts

**User:** Any authenticated user

**Steps:**

- User is viewing Calendar
- User notices warning icon on Feb 20-21
- User hovers over warning icon
- Tooltip shows:
  - "⚠️ Scheduling Conflict"
  - "2 events overlap in Retail department:"
  - "- Queen Street Store Flash Sale (Feb 15-22)"
  - "- Wellington Popup Store (Feb 20-27)"
- User understands:
  - Both events are Retail department
  - Both run simultaneously Feb 20-22
  - May cause resource conflicts (staff, inventory)
- User can:
  - Adjust event dates in Monday.com
  - Or coordinate resources to handle both

**Result:** User is alerted to scheduling conflicts

### View Events Table

**User:** Any authenticated user

**Steps:**

- User scrolls to "All Clearance Events" table (bottom)
- Table shows columns:
  - Event Title
  - Department
  - Type
  - Target Amount
  - Actual Amount
  - Progress %
  - Start Date
  - End Date
  - Status
- Table shows all 16 events (from Monday.com board)
- User can:
  - Sort by any column (click header)
  - Filter by department (dropdown above table)
  - Filter by status (dropdown)
  - Filter by date range (date pickers)
- User clicks "Department" dropdown
- Selects "Retail"
- Table filters to show only 5 Retail events
- User clicks "Progress %" header to sort ascending
- Table reorders to show lowest progress first
- User sees: "Wellington Popup Store" has 0% progress (not started)

**Result:** User can filter and analyze clearance events

## 11\. Syncing Monday.com Data

### Automatic Daily Sync

**User:** System (automated)

**Steps:**

- Cron job triggers at 2:00 AM NZT
- System calls: syncMondayStockClearance()
- Function executes:
  - Get Monday.com client with credentials
  - Call Monday.com GraphQL API:

query {

boards(ids: \[BOARD_ID\]) {

items_page {

items { id, name, column_values {...} }

}

}

}

- - Receive all items from Stock Clearance board
    - Parse column values (Department, Target Amount, Actual Amount, etc.)
    - Transform to stock clearance event format
    - Upsert into stock_clearance_events table (match on monday_item_id)
    - Calculate total actual clearance: \$1,245,000
    - Calculate progress: (\$1,245,000 / \$2,000,000) × 100 = 62.3%
    - Update Demand Planning KR2.1 progress to 62.3%

- If successful:
  - Log: "\[Monday Sync\] Successfully synced 16 events"
  - Update last_sync timestamp
- If error:
  - Log error and notify admin

**Result:** Stock clearance data syncs automatically every night

### Manual Sync (Admin)

**User:** Admin

**Steps:**

- User is on Stock Clearance Calendar
- User sees "Last Sync: 5 hours ago"
- User knows team just updated Monday.com board
- User wants to see latest data immediately
- User clicks "Sync Now" button (admin only)
- System shows confirmation modal
- User clicks "Sync Now"
- System shows loading spinner
- System sends: stockClearance.syncMondayData()
- Backend syncs Monday.com data
- System shows success toast: "Monday.com data synced. 2 events updated."
- "Last Sync" updates to "Just now"
- Calendar and metrics refresh with new data
- User sees updated actual amounts

**Result:** Manual sync completes and dashboard updates

## 12\. Receiving Weekly Status Report

### Automated Email Report

**User:** Project Owner (receives notification)

**Steps:**

- System cron job triggers: Monday 9:00 AM NZT
- System calls: sendWeeklyStatusReport()
- Function executes:
  - Query status changes from last 7 days
  - Query at-risk items (status = at_risk or behind)
  - Query completed items from last week
  - Calculate on-track percentage
  - Generate HTML email content
- System sends notification via notifyOwner():

Title: Weekly OKR Status Report

Content: \[HTML email with tables and metrics\]

- Project owner receives notification in:
  - Manus notification center (bell icon)
  - Email inbox (if email notifications enabled)
- Owner opens notification
- Email shows:
- **Summary**
  - Status Changes: 23
  - At-Risk Items: 8
  - Completed This Week: 3
  - On Track: 67.5%
- **At-Risk Items Requiring Attention**

<div class="joplin-table-wrapper"><table><thead><tr><th><ol><li>Type</li></ol></th><th><ol><li>Title</li></ol></th><th><ol><li>Status</li></ol></th><th><ol><li>Progress</li></ol></th></tr></thead><tbody><tr><td><ol><li>Department OKR</li></ol></td><td><ol><li>Retail: Grow revenue by 8%</li></ol></td><td><ol><li>Behind</li></ol></td><td><ol><li>38%</li></ol></td></tr><tr><td><ol><li>Key Result</li></ol></td><td><ol><li>Finance: Improve margin to 60%</li></ol></td><td><ol><li>At Risk</li></ol></td><td><ol><li>27%</li></ol></td></tr><tr><td><ol><li>...</li></ol></td><td><ol><li>...</li></ol></td><td><ol><li>...</li></ol></td><td><ol><li>...</li></ol></td></tr></tbody></table></div>

- **Recently Completed**
  - IT OKR 3.1: Launch live margin dashboard (Department OKR)
  - Sales KR 1.1.1: Secure 50 new school accounts (Key Result)
  - Retail Initiative: Team Tees Training Program (Initiative)
- Owner reviews report
- Owner takes action:
  - Schedules meetings for at-risk items
  - Congratulates teams on completed items
  - Monitors trends week-over-week

**Result:** Owner receives automated weekly status summary

## Edge Cases & Error Scenarios

### Scenario: User Loses Internet Connection

**Steps:**

- User is on KPI Cascade page
- User's internet connection drops
- User clicks "Expand" on a Company OKR
- System attempts to fetch child OKRs via tRPC
- Request times out (no network)
- System shows error toast:
  - "❌ Network error. Please check your connection and try again."
- User reconnects to internet
- User clicks "Expand" again
- Request succeeds, children load

**Result:** Network errors are handled gracefully with retry option

### Scenario: Session Expires

**Steps:**

- User is logged in and viewing dashboard
- User leaves tab open for 24 hours (session cookie expires)
- User returns and clicks "Update Status"
- System sends tRPC request
- Backend checks authentication: session invalid
- Backend returns 401 Unauthorized
- System detects auth error
- System redirects to login page
- User logs in again
- System redirects back to original page

**Result:** Expired sessions redirect to login

### Scenario: Concurrent Updates (Optimistic Locking)

**Steps:**

- User A and User B both open same Department OKR
- Current status: "Behind"
- User A changes status to "On Track" and saves
- User B (still seeing "Behind") changes status to "At Risk" and saves
- System processes User A's update first:
  - Status: Behind → On Track ✓
- System processes User B's update:
  - Expected old status: Behind
  - Actual current status: On Track (changed by User A)
  - Conflict detected
- System shows error to User B:
  - "⚠️ This item was updated by another user. Please refresh and try again."
- User B refreshes page
- User B sees current status: "On Track" (User A's change)
- User B can now make informed decision

**Result:** Concurrent updates are detected and prevented

### Scenario: Cin7 API Rate Limit

**Steps:**

- System attempts to sync Cin7 data
- Makes 100 API calls in 1 minute (rate limit: 60/min)
- Cin7 returns: 429 Too Many Requests
- System catches rate limit error
- System implements exponential backoff:
  - Wait 60 seconds
  - Retry request
- Retry succeeds
- Sync completes successfully
- Log: "\[Cin7 Sync\] Rate limit hit, retried successfully"

**Result:** Rate limits are handled with automatic retry

### Scenario: Monday.com Board Structure Changes

**Steps:**

- User renames "Target Amount" column to "Goal Amount" in Monday.com
- Nightly sync runs at 2 AM
- System fetches items from Monday.com
- System looks for column titled "Target Amount"
- Column not found (renamed to "Goal Amount")
- System logs warning: "\[Monday Sync\] Column 'Target Amount' not found"
- System sets target_amount to 0 for all events
- System sends notification to admin:
  - "⚠️ Monday.com sync warning: Expected column 'Target Amount' not found"
- Admin sees notification
- Admin either:
  - Renames column back to "Target Amount" in Monday.com
  - OR updates API client code to look for "Goal Amount"

**Result:** Schema changes are detected and admin is notified

## Summary

This document provides complete step-by-step workflows for all major user interactions in the SAS Sports OKR Dashboard, including:

- ✅ 12 primary workflows (authentication to weekly reports)
- ✅ 50+ detailed step sequences
- ✅ User actions, system responses, and validation logic
- ✅ Success states and error handling
- ✅ Edge cases and concurrent update scenarios
- ✅ Integration sync workflows (Cin7, Monday.com)

**Use this document alongside the System Prompt to fully understand both the technical implementation and the user experience.**