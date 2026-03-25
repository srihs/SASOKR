from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'okr_dashboard'

urlpatterns = [
    # Home redirects to KPI Cascade
    path('', views.home_redirect, name='home'),

    # KPI Cascade
    path('kpi-cascade/', views.KPICascadeView.as_view(), name='kpi_cascade'),

    # Fiscal Year CRUD (Admin only)
    path('fiscal-years/', views.FiscalYearListView.as_view(), name='fiscal_year_list'),
    path('fiscal-years/create/', views.FiscalYearCreateView.as_view(), name='fiscal_year_create'),
    path('fiscal-years/<int:pk>/update/', views.FiscalYearUpdateView.as_view(), name='fiscal_year_update'),
    path('fiscal-years/<int:pk>/delete/', views.FiscalYearDeleteView.as_view(), name='fiscal_year_delete'),

    # Cycle CRUD (Admin only)
    path('cycles/', views.CycleListView.as_view(), name='cycle_list'),
    path('cycles/create/', views.CycleCreateView.as_view(), name='cycle_create'),
    path('cycles/<int:pk>/update/', views.CycleUpdateView.as_view(), name='cycle_update'),
    path('cycles/<int:pk>/delete/', views.CycleDeleteView.as_view(), name='cycle_delete'),

    # Company OKR CRUD (Admin only)
    path('company-okrs/', views.CompanyOKRListView.as_view(), name='company_okr_list'),
    path('company-okr/create/', views.CompanyOKRCreateView.as_view(), name='company_okr_create'),
    path('company-okr/<int:pk>/update/', views.CompanyOKRUpdateView.as_view(), name='company_okr_update'),
    path('company-okr/<int:pk>/delete/', views.CompanyOKRDeleteView.as_view(), name='company_okr_delete'),

    # User Management (Admin only)
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/create/', views.UserCreateView.as_view(), name='user_create'),
    path('users/<int:pk>/update/', views.UserUpdateView.as_view(), name='user_update'),
    path('users/<int:pk>/delete/', views.UserDeleteView.as_view(), name='user_delete'),

    # Department Management (Admin only)
    path('departments/', views.DepartmentListView.as_view(), name='department_list'),
    path('departments/create/', views.DepartmentCreateView.as_view(), name='department_create'),
    path('departments/<int:pk>/update/', views.DepartmentUpdateView.as_view(), name='department_update'),
    path('departments/<int:pk>/delete/', views.DepartmentDeleteView.as_view(), name='department_delete'),

    # Department OKR CRUD (Admin only)
    path('department-okrs/', views.DepartmentOKRListView.as_view(), name='department_okr_list'),
    path('department-okr/create/<int:step>/', views.DepartmentOKRWizardView.as_view(), name='department_okr_create'),
    path('department-okr/create/cancel/', views.department_okr_create_cancel, name='department_okr_create_cancel'),
    path('department-okr/<int:pk>/update/', views.DepartmentOKRUpdateView.as_view(), name='department_okr_update'),
    path('department-okr/<int:pk>/delete/', views.DepartmentOKRDeleteView.as_view(), name='department_okr_delete'),

    # Key Result CRUD (Admin only)
    path('key-results/', views.KeyResultListView.as_view(), name='key_result_list'),
    path('key-result/create/', views.KeyResultCreateView.as_view(), name='key_result_create'),
    path('key-result/<int:pk>/update/', views.KeyResultUpdateView.as_view(), name='key_result_update'),
    path('key-result/<int:pk>/delete/', views.KeyResultDeleteView.as_view(), name='key_result_delete'),

    # Initiative Management (Admin only)
    path('initiatives/', views.InitiativeListView.as_view(), name='initiative_list'),
    path('initiative/create/', views.InitiativeCreateView.as_view(), name='initiative_create'),
    path('initiative/<int:pk>/update/', views.InitiativeUpdateView.as_view(), name='initiative_update'),
    path('initiative/<int:pk>/delete/', views.InitiativeDeleteView.as_view(), name='initiative_delete'),

    # Authentication
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='okr_dashboard/login.html'),
        name='login'
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(next_page='okr_dashboard:login'),
        name='logout'
    ),
]
