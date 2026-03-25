# OKR System Application Plan

## 1. Introduction

This document outlines the comprehensive plan for developing an Objectives and Key Results (OKR) system for SAS Sports, incorporating requirements from the "OKR Dashboard System Prompt" and "OKR Dashboard User Workflows" documents. The application is designed to be a straightforward, robust web application built using the Django framework, utilizing standard HTML and JavaScript for the frontend. This plan provides the necessary architecture, data models, business logic, user roles, and feature specifications for an AI agent to build the system.

## 2. System Architecture

The OKR system will follow the standard Django Model-View-Template (MVT) architectural pattern. This approach ensures a clean separation of concerns, making the application maintainable and scalable.

*   **Models**: Define the data structure for Cycles, Company OKRs, Department OKRs, Key Results, Initiatives, Users, and Status Change Logs, interacting with the database via the Django Object-Relational Mapping (ORM) system.
*   **Views**: Handle the business logic, process incoming HTTP requests, interact with the models to retrieve or update data, and render the appropriate templates.
*   **Templates**: Render the user interface using Django's templating engine, combined with standard HTML, CSS, and vanilla JavaScript for dynamic interactions.
*   **URLs**: Define the routing configuration, mapping specific URL patterns to their corresponding views.
*   **Database**: SQLite will be used for local development and testing, while PostgreSQL is recommended for the production environment.

## 3. Data Models

The core data models are designed to capture the essential elements of the OKR framework, including hierarchical objectives, measurable key results, supporting initiatives, and a comprehensive audit trail.

### 3.1. User Model

The application will leverage Django's built-in `User` model (`django.contrib.auth.models.User`) for authentication and authorization. This provides a secure and standard way to manage user accounts, passwords, and sessions. Each OKR entity will be associated with a user for ownership. The `User` model will be extended to include a `role` field for access control.

```python
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        DEPARTMENT_LEAD = "department_lead", "Department Lead"
        VIEWER = "viewer", "Viewer"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER)

    # Add related_name to avoid clashes with auth.User.groups and auth.User.user_permissions
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_name="custom_user_set",
        related_query_name="custom_user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="custom_user_set",
        related_query_name="custom_user",
    )

    def __str__(self):
        return self.username
```

### 3.2. FiscalYear Model

Represents the fiscal year for which OKRs are set.

```python
from django.db import models

class FiscalYear(models.Model):
    year = models.IntegerField(unique=True)
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return str(self.year)
```

### 3.3. Cycle Model

Represents a time period (e.g., a quarter) within which Objectives and Key Results are set and tracked. This allows for clear temporal segmentation of OKRs.

```python
from django.db import models

class Cycle(models.Model):
    name = models.CharField(max_length=100, help_text="e.g., Q1 2026, Annual 2026")
    fiscal_year = models.ForeignKey(FiscalYear, on_delete=models.CASCADE, related_name='cycles')
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True, help_text="Indicates if this is the current active cycle.")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.fiscal_year.year})"
```

### 3.4. CompanyOKR Model

Represents a high-level, qualitative goal for the entire company. These cascade to Department OKRs.

```python
from django.db import models
from django.conf import settings

class CompanyOKR(models.Model):
    cycle = models.ForeignKey(Cycle, on_delete=models.CASCADE, related_name='company_okrs')
    title = models.CharField(max_length=255, help_text="A clear, inspiring company-wide goal.")
    description = models.TextField(blank=True, null=True, help_text="Detailed description of the company objective.")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='owned_company_okrs', help_text="Department Lead responsible for this Company OKR.")
    target_completion_date = models.DateField(null=True, blank=True)
    progress = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, help_text="Overall progress percentage.")
    status = models.CharField(
        max_length=20,
        choices=[('not_started', 'Not Started'), ('on_track', 'On Track'), ('at_risk', 'At Risk'), ('behind', 'Behind'), ('completed', 'Completed')],
        default='not_started',
        help_text="Current status of the company OKR."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
```

### 3.5. Department Model

Represents the different departments within the company.

```python
from django.db import models

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    # Add a foreign key to a Department Lead user if needed

    def __str__(self):
        return self.name
```

### 3.6. DepartmentOKR Model

Represents a high-level, qualitative goal for a specific department, linked to a Company OKR.

```python
from django.db import models
from django.conf import settings

class DepartmentOKR(models.Model):
    company_okr = models.ForeignKey(CompanyOKR, on_delete=models.CASCADE, related_name='department_okrs', help_text="Parent Company OKR.")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='department_okrs')
    title = models.CharField(max_length=255, help_text="A clear, inspiring department-specific goal.")
    description = models.TextField(blank=True, null=True, help_text="Detailed description of the department objective.")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='owned_department_okrs', help_text="Department Lead responsible for this Department OKR.")
    target_date = models.DateField(null=True, blank=True)
    progress = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, help_text="Overall progress percentage.")
    status = models.CharField(
        max_length=20,
        choices=[('not_started', 'Not Started'), ('on_track', 'On Track'), ('at_risk', 'At Risk'), ('behind', 'Behind'), ('completed', 'Completed')],
        default='not_started',
        help_text="Current status of the department OKR."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
```

### 3.7. KeyResult Model

The `KeyResult` model represents a measurable, quantitative outcome that indicates progress towards an associated Department OKR. It includes fields for target and current values, units, and a status to reflect progress.

```python
from django.db import models
from django.conf import settings

class KeyResult(models.Model):
    department_okr = models.ForeignKey(DepartmentOKR, on_delete=models.CASCADE, related_name='key_results', help_text="Parent Department OKR.")
    title = models.CharField(max_length=255, help_text="A measurable outcome.")
    description = models.TextField(blank=True, null=True, help_text="Detailed description of the key result.")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='owned_key_results', help_text="Owner of the Key Result.")
    type = models.CharField(
        max_length=20,
        choices=[('numeric', 'Numeric'), ('percentage', 'Percentage'), ('boolean', 'Boolean')],
        default='numeric',
        help_text="Type of key result (Numeric, Percentage, Boolean)."
    )
    target_value = models.DecimalField(max_digits=10, decimal_places=2, help_text="The goal value to achieve.")
    current_value = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="The current progress value.")
    unit = models.CharField(max_length=50, blank=True, help_text="e.g., %, $, users, features")
    progress = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, help_text="Calculated progress percentage.")
    status = models.CharField(
        max_length=20,
        choices=[('not_started', 'Not Started'), ('on_track', 'On Track'), ('at_risk', 'At Risk'), ('behind', 'Behind'), ('completed', 'Completed')],
        default='not_started',
        help_text="Current status of the key result."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_progress(self):
        if self.target_value == 0:
            self.progress = 0.00
        else:
            self.progress = (self.current_value / self.target_value) * 100
        self.save()

    def __str__(self):
        return f"{self.title} ({self.progress}%)"
```

### 3.8. Initiative Model

The `Initiative` model represents specific projects or tasks that contribute directly to the progress of a Key Result. This provides a granular level of action tracking.

```python
from django.db import models
from django.conf import settings

class Initiative(models.Model):
    key_result = models.ForeignKey(KeyResult, on_delete=models.CASCADE, related_name='initiatives', help_text="Parent Key Result.")
    title = models.CharField(max_length=255, help_text="A specific project or task supporting a Key Result.")
    description = models.TextField(blank=True, null=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='owned_initiatives', help_text="Owner of the Initiative.")
    status = models.CharField(
        max_length=20,
        choices=[('todo', 'To Do'), ('in_progress', 'In Progress'), ('done', 'Done')],
        default='todo',
        help_text="Current status of the initiative."
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Allocated budget for the initiative.")
    actual_spend = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Actual expenditure on the initiative.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
```

### 3.9. StatusChangeLog Model (Audit Trail)

Tracks the history of all manual status changes for Company OKRs, Department OKRs, Key Results, and Initiatives.

```python
from django.db import models
from django.conf import settings

class StatusChangeLog(models.Model):
    ENTITY_TYPES = [
        ('company_okr', 'Company OKR'),
        ('department_okr', 'Department OKR'),
        ('key_result', 'Key Result'),
        ('initiative', 'Initiative'),
    ]
    entity_type = models.CharField(max_length=20, choices=ENTITY_TYPES)
    entity_id = models.IntegerField()
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Status change for {self.entity_type} {self.entity_id} from {self.old_status} to {self.new_status}"
```

## 4. Feature Set

The application will include the following core features, designed to support the complete OKR cycle and user workflows.

### 4.1. Authentication and User Management
*   **Login/Logout**: Standard user authentication using Django's built-in views, integrated with Manus OAuth. The system will redirect to the Manus OAuth login page if not logged in, and create a session cookie upon successful authentication. Users will land on the Home page (`/`).
*   **Registration**: A simple registration form for new users to create an account.
*   **User Roles**: Implementation of Admin, Department Lead, and Viewer roles with corresponding permissions. Access control will be enforced by checking `user.role` in backend procedures.
    *   **Admin**: Full access to all features, can edit any OKR/KR/Initiative, can bulk update statuses, can view audit logs, and manage integrations.
    *   **Department Lead**: View all data, edit only their department's OKRs/KRs/Initiatives, cannot bulk update, and cannot access admin features.
    *   **Viewer**: Read-only access, can view dashboards and reports, cannot edit any data.
*   **Profile**: A basic profile page displaying user information and their assigned role.

### 4.2. Cycle and Fiscal Year Management
*   **Create/Manage Fiscal Years**: Define and manage fiscal years (e.g., FY2027, FY2028).
*   **Create/Manage Cycles**: Define and manage time-based cycles (e.g., quarters, annual periods) for OKRs within a fiscal year.
*   **Active Cycle Selection**: Users can select the current active cycle to view relevant OKRs.

### 4.3. Dashboard and KPI Cascade View
*   **Overview Dashboard**: A central dashboard displaying a summary of the user's active Objectives (Company and Department) and their overall progress within the selected cycle.
*   **KPI Cascade View**: An expandable tree structure visualizing the entire OKR hierarchy (Company -> Department -> Key Results -> Initiatives) with progress bars, status indicators (color-coded: green/orange/red/gray), and owner names. Users can click expand/collapse arrows to show/hide children and hover over progress bars for tooltips (e.g., "45 of 100 (45%)").
*   **Filtering**: Ability to filter the KPI Cascade by department (default: "All Departments"), status (default: "All Statuses"), and fiscal year (default: current year). Filtering will dynamically update the displayed hierarchy.

### 4.4. OKR Management (Company, Department, Key Result, Initiative)
*   **Create OKR/KR/Initiative**: Modals with forms to define new entities. These forms will include:
    *   **Company OKR (Admin only)**: Title (required), Description (optional), Owner (text input, optional), Target Completion Date (date picker, optional), Fiscal Year (dropdown).
    *   **Department OKR (Admin/Department Lead)**: Parent Company OKR (dropdown, required), Department (dropdown, required), Title (required), Description (optional), Owner (text input, optional), Target Completion Date (date picker, optional).
    *   **Key Result (Admin/Department Lead)**: Parent Department OKR (dropdown, required), Title (required), Description (optional), Owner (text input, optional), Type (dropdown: Numeric, Percentage, Boolean), Target Value (number input, required, conditional on Type), Unit (text input, optional, conditional on Type).
    *   **Initiative (Admin/Department Lead)**: Parent Key Result (dropdown, required), Title (required), Description (optional), Owner (text input, optional), Start Date (date picker, optional), End Date (date picker, optional), Budget (number input, optional).
*   **List Views**: Dedicated pages or sections to list and manage Company OKRs, Department OKRs, Key Results, and Initiatives.
*   **Detail Views**: Detailed pages for each entity, showing all associated children (e.g., Objective detail showing its Key Results).
*   **Edit/Delete**: Functionality to modify or remove existing OKRs, KRs, and Initiatives, subject to user roles and permissions.

### 4.5. Progress Tracking and Status Management
*   **Update Key Result Progress**: A dedicated interface (modal) to update the `current_value` of a Key Result. This action will automatically:
    *   Recalculate the Key Result's `progress` percentage.
    *   Update the Key Result's `status` based on predefined rules:
        *   0% progress → `not_started`
        *   1-69% progress → `behind`
        *   70-89% progress → `at_risk`
        *   90-100% progress → `on_track`
        *   100% progress → `completed`
    *   Create a `ProgressUpdate` record with previous/new values and an optional comment.
    *   **Validation**: New `current_value` must be greater than or equal to the previous `current_value` (unless admin override).
*   **Manual Status Override**: Admin users can manually override the status of any OKR or Key Result, regardless of its calculated progress. This action will be logged in the `StatusChangeLog`. **Validation**: Cannot set status to `behind` or `at_risk` if progress is 0%; must be `not_started` for 0% progress.
*   **Status Audit Log**: A dedicated `/audit-log` page (Admin only) displaying a complete history of all manual status changes. This log will be filterable by date range, entity type, user, old/new status, and full-text search (entity titles, user names, emails). It will also support CSV export with all filters applied, showing item count. The display will be a table with columns: Timestamp, Entity Type, Entity Title, Old Status, New Status, Changed By, Notes.
*   **Bulk Status Update**: Admin-only feature allowing selection of multiple Department OKRs, Key Results, or Initiatives using checkboxes and updating their status in one action via a modal. This will apply the same validation rules as individual updates, log each item's status change separately in the `StatusChangeLog`, and send an email summary to each project owner.

### 4.6. Integrations and Dashboards
*   **Live Margin Dashboard**: A dedicated `/margin-dashboard` page (accessible by any authenticated user) to track gross margin improvement. Data will be sourced from Cin7 Core API (inventory/sales system) and updated daily at 2 AM NZT. Metrics displayed will include current blended margin %, progress to 60% target, customer-level margins, and product-level margins. This will automatically update Finance OKR 2.1 progress when margin improves.
*   **Stock Clearance Calendar**: A dedicated `/stock-clearance` page (accessible by any authenticated user) displaying a calendar view of stock clearance targets. Data will be sourced from Monday.com via GraphQL API and updated daily. This will automatically update Demand Planning KR2.1 progress when stock clearance improves.

### 4.7. Notifications and Reporting
*   **Weekly Status Reports**: Automated weekly email summaries for each user, containing their OKRs, KRs, progress updates, and upcoming deadlines. The system will send emails to the user's registered email address.

### 4.8. User Interface (UI/UX)
*   **Responsive Design**: The application will be fully responsive, adapting to desktop and mobile browser views.
*   **Intuitive Navigation**: A clear sidebar navigation with menu items for Home, KPI Cascade, expandable Departments (Sales, Production, Finance, Demand Planning, Front End, IT, Retail, SAS Creative), Audit Log (Admin only), Margin Dashboard, and Stock Clearance.
*   **Breadcrumbs**: Navigation breadcrumbs will update at the top of the page.
*   **Toasts/Notifications**: System feedback for successful operations (e.g., "Company OKR created successfully", "Key Result progress updated successfully").

## 5. Technology Stack

-   **Backend**: Django (Python)
-   **Frontend**: HTML, CSS, JavaScript (vanilla or light libraries like jQuery if needed for dynamic elements)
-   **Database**: PostgreSQL (production), SQLite (development)
-   **Authentication**: Django's built-in authentication with Manus OAuth integration.
-   **API Integration**: Direct API calls for Cin7 Core and Monday.com (GraphQL).

## 6. Development Steps for AI Agent

To build this application, the AI agent should follow these sequential steps:

1.  **Project Setup**: Initialize a new Django project and a core application (e.g., `okr_dashboard`). Configure the database settings to use PostgreSQL for production and SQLite for development.
2.  **User Model Extension**: Implement the custom `User` model with `Role` choices (Admin, Department Lead, Viewer) as defined in Section 3.1. Ensure `AUTH_USER_MODEL` is set correctly in Django settings.
3.  **Model Creation**: Implement the `FiscalYear`, `Cycle`, `Department`, `CompanyOKR`, `DepartmentOKR`, `KeyResult`, `Initiative`, and `StatusChangeLog` models as defined in Section 3. Pay close attention to foreign key relationships, `related_name` attributes, and `help_text` for clarity. Create and apply the database migrations.
4.  **Admin Interface**: Register all models with the Django admin site to allow for easy data management during development. Customize admin views as necessary for better usability.
5.  **URL Routing**: Define the URL patterns for all application views, including:
    *   Authentication (login, logout, registration).
    *   Home page (`/`).
    *   KPI Cascade view (`/kpi-cascade`).
    *   Department detail pages (`/department/:departmentName`).
    *   Status Audit Log (`/audit-log`).
    *   Live Margin Dashboard (`/margin-dashboard`).
    *   Stock Clearance Calendar (`/stock-clearance`).
    *   Views for creating, editing, and deleting OKR entities.
6.  **Views Implementation**: Create the Django views (using class-based views or function-based views) to handle the logic for each feature outlined in Section 4. Implement:
    *   **Authentication Views**: Handle Manus OAuth integration, session management.
    *   **Dashboard Views**: Fetch and display summary OKR data.
    *   **KPI Cascade View**: Retrieve hierarchical OKR data, apply filtering logic (department, status, fiscal year), and prepare data for tree-like display.
    *   **OKR Management Views**: Handle form submissions for creating, updating, and deleting Company OKRs, Department OKRs, Key Results, and Initiatives. Implement validation rules.
    *   **Progress Update Views**: Process `current_value` updates for Key Results, trigger progress and status recalculations, and create `ProgressUpdate` records.
    *   **Status Override Views**: Allow Admin users to manually change status, enforcing validation rules and logging changes in `StatusChangeLog`.
    *   **Bulk Status Update Views**: Handle bulk updates for selected entities, applying validation, logging, and triggering email notifications.
    *   **Audit Log View**: Retrieve and display `StatusChangeLog` records with filtering and CSV export functionality.
    *   **Integration Dashboards**: Fetch and display data from Cin7 and Monday.com APIs.
    *   **Role-Based Access Control**: Ensure all views enforce appropriate permissions based on the user's role (Admin, Department Lead, Viewer) using decorators or mixins.
7.  **Template Creation**: Develop the HTML templates for each view, incorporating a lightweight CSS framework (e.g., Bootstrap or Tailwind CSS for basic styling) for a responsive design. Use vanilla JavaScript for dynamic interactions such as modal forms, expand/collapse functionality in the KPI Cascade, and progress bar tooltips. Ensure consistent UI/UX across the application.
8.  **Form Handling**: Implement Django forms for creating and updating all OKR entities. Ensure proper validation and error handling as per business rules (e.g., non-empty titles, valid dates, numeric values).
9.  **Business Logic Implementation**: Embed the status calculation rules, manual override logic, and data validation directly within the models (e.g., `save` methods, custom methods) and views to ensure data integrity.
10. **API Integrations**: Develop the necessary Python code to interact with the Cin7 Core API and Monday.com GraphQL API for data synchronization. This will involve handling API keys, request/response parsing, and error handling.
11. **Automated Tasks**: Set up Django management commands or Celery tasks for:
    *   Daily data synchronization with Cin7 and Monday.com.
    *   Weekly email reports to users.
12. **Testing**: Write comprehensive unit and integration tests for models, views, forms, business logic, and API integrations to ensure all functionality works as expected and meets the specified requirements.

## 7. Future Enhancements (Out of Scope for Initial Build)

The following features are not included in this initial plan but could be considered for future iterations:

*   Advanced analytics and customizable reporting dashboards.
*   Real-time notifications beyond email (e.g., Slack integration).
*   AI-assisted OKR drafting and suggestions.
*   More granular role-based access control (e.g., custom permissions).
*   Team-based OKRs with complex alignment structures.
