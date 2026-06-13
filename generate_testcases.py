import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime

# Create workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Test Cases"

# Define styles
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)
alt_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

# Headers
headers = [
    "Test ID", "Endpoint", "Method", "Test Category", "Description", 
    "Auth Type", "Input/Payload", "Expected Status", "Expected Behavior",
    "Risk Level", "Execution Priority"
]

ws.append(headers)

# Style header row
for col in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = border

# Set column widths
ws.column_dimensions['A'].width = 10
ws.column_dimensions['B'].width = 20
ws.column_dimensions['C'].width = 10
ws.column_dimensions['D'].width = 18
ws.column_dimensions['E'].width = 35
ws.column_dimensions['F'].width = 15
ws.column_dimensions['G'].width = 30
ws.column_dimensions['H'].width = 18
ws.column_dimensions['I'].width = 35
ws.column_dimensions['J'].width = 12
ws.column_dimensions['K'].width = 15

# Test case data
test_cases = [
    # POST /auth/signup - 10 tests
    (1, "/auth/signup", "POST", "Input Validation", "Valid signup with all fields", "None", '{"full_name":"John Doe","email":"john@test.com","mobile":"9876543210","password":"Pass123!"}', "200", "User account created successfully", "Low", "P0"),
    (2, "/auth/signup", "POST", "Input Validation", "Signup with invalid email format", "None", '{"full_name":"John","email":"invalid-email","mobile":"9876543210","password":"Pass123!"}', "422", "Validation error for email", "Low", "P1"),
    (3, "/auth/signup", "POST", "Input Validation", "Signup with empty full_name", "None", '{"full_name":"","email":"john@test.com","mobile":"9876543210","password":"Pass123!"}', "422", "Validation error - empty field", "Low", "P1"),
    (4, "/auth/signup", "POST", "Input Validation", "Signup with weak password (less than 8 chars)", "None", '{"full_name":"John","email":"john@test.com","mobile":"9876543210","password":"Pass1"}', "422", "Validation error - weak password", "Medium", "P1"),
    (5, "/auth/signup", "POST", "Input Validation", "Signup with invalid mobile format", "None", '{"full_name":"John","email":"john@test.com","mobile":"invalid","password":"Pass123!"}', "422", "Validation error for mobile", "Low", "P1"),
    (6, "/auth/signup", "POST", "Duplicate Check", "Signup with existing email", "None", '{"full_name":"John","email":"existing@test.com","mobile":"9876543210","password":"Pass123!"}', "400", "Email already registered error", "Low", "P0"),
    (7, "/auth/signup", "POST", "Duplicate Check", "Signup with existing mobile", "None", '{"full_name":"John","email":"new@test.com","mobile":"9999999999","password":"Pass123!"}', "400", "Mobile already registered error", "Low", "P0"),
    (8, "/auth/signup", "POST", "SQL Injection", "SQL injection in email field", "None", '{"full_name":"John","email":"test@test.com\' OR \'1\'=\'1","mobile":"9876543210","password":"Pass123!"}', "422", "Rejected or sanitized", "High", "P0"),
    (9, "/auth/signup", "POST", "SQL Injection", "SQL injection in full_name field", "None", '{"full_name":"John\'; DROP TABLE users;--","email":"john@test.com","mobile":"9876543210","password":"Pass123!"}', "422", "Rejected or sanitized", "High", "P0"),
    (10, "/auth/signup", "POST", "Boundary Test", "Signup with very long email (500 chars)", "None", '{"full_name":"John","email":"' + 'a'*480 + '@test.com","mobile":"9876543210","password":"Pass123!"}', "422", "Validation error or truncated", "Low", "P2"),

    # POST /auth/login - 10 tests
    (11, "/auth/login", "POST", "Happy Path", "Valid login with email", "None", '{"identifier":"test@test.com","password":"correct_password"}', "200", "Returns JWT token and user data", "Low", "P0"),
    (12, "/auth/login", "POST", "Happy Path", "Valid login with mobile", "None", '{"identifier":"9876543210","password":"correct_password"}', "200", "Returns JWT token and user data", "Low", "P0"),
    (13, "/auth/login", "POST", "Authentication", "Login with wrong password", "None", '{"identifier":"test@test.com","password":"wrong_password"}', "401", "Invalid credentials error", "Low", "P0"),
    (14, "/auth/login", "POST", "Authentication", "Login with non-existent email", "None", '{"identifier":"nonexistent@test.com","password":"Pass123!"}', "401", "Invalid credentials error", "Low", "P0"),
    (15, "/auth/login", "POST", "Authentication", "Login with non-existent mobile", "None", '{"identifier":"9999888877","password":"Pass123!"}', "401", "Invalid credentials error", "Low", "P0"),
    (16, "/auth/login", "POST", "Input Validation", "Login with empty identifier", "None", '{"identifier":"","password":"Pass123!"}', "422", "Validation error", "Low", "P1"),
    (17, "/auth/login", "POST", "Input Validation", "Login with empty password", "None", '{"identifier":"test@test.com","password":""}', "422", "Validation error", "Low", "P1"),
    (18, "/auth/login", "POST", "SQL Injection", "SQL injection in identifier", "None", '{"identifier":"test@test.com\' OR \'1\'=\'1","password":"password"}', "401", "Rejected or failed login", "High", "P0"),
    (19, "/auth/login", "POST", "Brute Force", "Login attempt after 5 failures", "None", '{"identifier":"test@test.com","password":"wrongpass"}', "401", "Still returns 401, consider rate limiting", "High", "P0"),
    (20, "/auth/login", "POST", "Timing Attack", "Check response time for existing vs non-existing user", "None", '{"identifier":"existing@test.com","password":"pass"}', "401", "Response timing should be consistent", "Medium", "P1"),

    # POST /financial/income - 10 tests
    (21, "/financial/income", "POST", "Authentication", "Missing Bearer token", "Bearer", '{"category":"Salary","amount":5000}', "401", "Unauthorized", "High", "P0"),
    (22, "/financial/income", "POST", "Authentication", "Invalid Bearer token", "Bearer: invalid.token.value", '{"category":"Salary","amount":5000}', "401", "Unauthorized", "High", "P0"),
    (23, "/financial/income", "POST", "Authorization", "Valid token should set user_id from JWT", "Bearer: valid_token", '{"category":"Salary","amount":5000}', "200", "Income assigned to authenticated user", "High", "P0"),
    (24, "/financial/income", "POST", "Security", "X-User-Id header should not override JWT user", "Bearer: valid_token", '{"category":"Salary","amount":5000}', "200", "Header ignored, uses JWT user", "Critical", "P0"),
    (25, "/financial/income", "POST", "Input Validation", "Valid income entry", "Bearer: valid_token", '{"category":"Salary","amount":50000,"notes":"Monthly salary"}', "200", "Income added successfully", "Low", "P0"),
    (26, "/financial/income", "POST", "Input Validation", "Income with negative amount", "Bearer: valid_token", '{"category":"Salary","amount":-5000}', "422", "Validation error - negative amount", "Low", "P1"),
    (27, "/financial/income", "POST", "Input Validation", "Income with zero amount", "Bearer: valid_token", '{"category":"Salary","amount":0}', "422", "Validation error - zero amount", "Low", "P1"),
    (28, "/financial/income", "POST", "Input Validation", "Income with missing category", "Bearer: valid_token", '{"amount":5000}', "422", "Validation error - missing field", "Low", "P1"),
    (29, "/financial/income", "POST", "SQL Injection", "SQL injection in category field", "Bearer: valid_token", '{"category":"Salary\'; DROP TABLE financial_transactions;--","amount":5000}', "422", "Rejected or sanitized", "High", "P0"),
    (30, "/financial/income", "POST", "Boundary Test", "Income with very large amount (10^15)", "Bearer: valid_token", '{"category":"Salary","amount":1000000000000000}', "200/422", "Should handle large numbers safely", "Medium", "P1"),

    # POST /financial/expense - 10 tests
    (31, "/financial/expense", "POST", "Authentication", "Missing Bearer token", "Bearer", '{"category":"Groceries","amount":500}', "401", "Unauthorized", "High", "P0"),
    (32, "/financial/expense", "POST", "Security", "X-User-Id header should not override JWT user", "Bearer: valid_token", '{"category":"Groceries","amount":500}', "200", "Header ignored, uses JWT user", "High", "P0"),
    (33, "/financial/expense", "POST", "Security", "Attempt IDOR via header mismatch", "Bearer: valid_token", '{"category":"Groceries","amount":500}', "200", "Header ignored, uses JWT user", "Critical", "P0"),
    (34, "/financial/expense", "POST", "Input Validation", "Valid expense entry", "Bearer: valid_token", '{"category":"Groceries","amount":500,"notes":"Weekly shopping"}', "200", "Expense added successfully", "Low", "P0"),
    (35, "/financial/expense", "POST", "Input Validation", "Expense with negative amount", "Bearer: valid_token", '{"category":"Groceries","amount":-500}', "422", "Validation error", "Low", "P1"),
    (36, "/financial/expense", "POST", "Input Validation", "Expense with missing amount", "Bearer: valid_token", '{"category":"Groceries"}', "422", "Validation error", "Low", "P1"),
    (37, "/financial/expense", "POST", "Input Validation", "Expense with special characters in category", "Bearer: valid_token", '{"category":"Grocery <script>alert(1)</script>","amount":500}', "200/422", "Should sanitize or reject XSS", "High", "P0"),
    (38, "/financial/expense", "POST", "SQL Injection", "NoSQL/SQL injection in notes", "Bearer: valid_token", '{"category":"Food","amount":500,"notes":"Test\'; DROP TABLE--"}', "422", "Sanitized or rejected", "High", "P0"),
    (39, "/financial/expense", "POST", "Boundary Test", "Expense with decimal amount", "Bearer: valid_token", '{"category":"Groceries","amount":99.99}', "200", "Should accept decimal values", "Low", "P2"),
    (40, "/financial/expense", "POST", "Date Test", "Expense with future date", "Bearer: valid_token", '{"category":"Groceries","amount":500,"tx_date":"2099-12-31"}', "200/422", "Should validate date is not in future", "Medium", "P1"),

    # POST /financial/asset - 10 tests
    (41, "/financial/asset", "POST", "Authentication", "Missing Bearer token", "Bearer", '{"asset_name":"Car","asset_type":"Vehicle","amount":200000}', "401", "Unauthorized", "High", "P0"),
    (42, "/financial/asset", "POST", "Security", "X-User-Id header should not override JWT user", "Bearer: valid_token", '{"asset_name":"Car","asset_type":"Vehicle","amount":200000}', "200", "Header ignored, uses JWT user", "High", "P0"),
    (43, "/financial/asset", "POST", "Security", "Attempt IDOR via header mismatch", "Bearer: valid_token", '{"asset_name":"Car","asset_type":"Vehicle","amount":200000}', "200", "Header ignored, uses JWT user", "Critical", "P0"),
    (44, "/financial/asset", "POST", "Input Validation", "Valid asset entry", "Bearer: valid_token", '{"asset_name":"Savings Account","asset_type":"Bank Account","amount":10000}', "200", "Asset added successfully", "Low", "P0"),
    (45, "/financial/asset", "POST", "Input Validation", "Asset with negative amount", "Bearer: valid_token", '{"asset_name":"Car","asset_type":"Vehicle","amount":-200000}', "422", "Validation error", "Low", "P1"),
    (46, "/financial/asset", "POST", "Input Validation", "Asset with missing asset_type", "Bearer: valid_token", '{"asset_name":"Car","amount":200000}', "422", "Validation error", "Low", "P1"),
    (47, "/financial/asset", "POST", "Input Validation", "Asset with empty asset_name", "Bearer: valid_token", '{"asset_name":"","asset_type":"Vehicle","amount":200000}', "422", "Validation error", "Low", "P1"),
    (48, "/financial/asset", "POST", "SQL Injection", "SQL injection in asset_name", "Bearer: valid_token", '{"asset_name":"Car\'; DROP TABLE--","asset_type":"Vehicle","amount":200000}', "422", "Sanitized", "High", "P0"),
    (49, "/financial/asset", "POST", "XSS", "XSS payload in asset_type", "Bearer: valid_token", '{"asset_name":"Car","asset_type":"<img src=x onerror=alert(1)>","amount":200000}', "200/422", "Should sanitize or reject", "High", "P0"),
    (50, "/financial/asset", "POST", "Boundary Test", "Asset with extremely large value", "Bearer: valid_token", '{"asset_name":"Property","asset_type":"Real Estate","amount":999999999999}', "200", "Should handle large numbers", "Low", "P2"),

    # POST /financial/liability - 10 tests
    (51, "/financial/liability", "POST", "Authentication", "Missing Bearer token", "Bearer", '{"liability_name":"Car Loan","outstanding_amount":150000,"monthly_payment":5000}', "401", "Unauthorized", "High", "P0"),
    (52, "/financial/liability", "POST", "Security", "X-User-Id header should not override JWT user", "Bearer: valid_token", '{"liability_name":"Car Loan","outstanding_amount":150000,"monthly_payment":5000}', "200", "Header ignored, uses JWT user", "High", "P0"),
    (53, "/financial/liability", "POST", "Security", "Attempt IDOR via header mismatch", "Bearer: valid_token", '{"liability_name":"Car Loan","outstanding_amount":150000,"monthly_payment":5000}', "200", "Header ignored, uses JWT user", "Critical", "P0"),
    (54, "/financial/liability", "POST", "Input Validation", "Valid liability entry", "Bearer: valid_token", '{"liability_name":"Home Loan","outstanding_amount":500000,"monthly_payment":15000,"interest_rate":5.5}', "200", "Liability added", "Low", "P0"),
    (55, "/financial/liability", "POST", "Input Validation", "Liability with negative outstanding_amount", "Bearer: valid_token", '{"liability_name":"Loan","outstanding_amount":-50000,"monthly_payment":5000}', "422", "Validation error", "Low", "P1"),
    (56, "/financial/liability", "POST", "Input Validation", "Liability with negative interest_rate", "Bearer: valid_token", '{"liability_name":"Loan","outstanding_amount":50000,"monthly_payment":5000,"interest_rate":-2}', "422", "Validation error", "Low", "P1"),
    (57, "/financial/liability", "POST", "Input Validation", "Liability with missing monthly_payment", "Bearer: valid_token", '{"liability_name":"Loan","outstanding_amount":50000,"interest_rate":5.5}', "422", "Validation error", "Low", "P1"),
    (58, "/financial/liability", "POST", "Logic Error", "Monthly payment greater than outstanding amount", "Bearer: valid_token", '{"liability_name":"Loan","outstanding_amount":50000,"monthly_payment":100000}', "200/422", "Should validate business logic", "Medium", "P1"),
    (59, "/financial/liability", "POST", "SQL Injection", "SQL injection in liability_name", "Bearer: valid_token", '{"liability_name":"Loan\'; DELETE FROM--","outstanding_amount":50000,"monthly_payment":5000}', "422", "Sanitized", "High", "P0"),
    (60, "/financial/liability", "POST", "Boundary Test", "Interest rate with many decimal places", "Bearer: valid_token", '{"liability_name":"Loan","outstanding_amount":50000,"monthly_payment":5000,"interest_rate":5.123456789}', "200", "Handles precision correctly", "Low", "P2"),

    # GET /dashboard/summary - 10 tests
    (61, "/dashboard/summary", "GET", "Authentication", "Missing Bearer token", "Bearer", "N/A", "401", "Unauthorized", "High", "P0"),
    (62, "/dashboard/summary", "GET", "Authentication", "Invalid Bearer token", "Bearer: invalid.token.value", "N/A", "401", "Unauthorized", "High", "P0"),
    (63, "/dashboard/summary", "GET", "Authentication", "Malformed Bearer header (no space)", "Bearer:token123", "N/A", "401", "Unauthorized", "High", "P0"),
    (64, "/dashboard/summary", "GET", "Authorization", "Expired JWT token", "Bearer: expired_token", "N/A", "401", "Token expired error", "High", "P0"),
    (65, "/dashboard/summary", "GET", "Happy Path", "Valid Bearer token - User 1", "Bearer: valid_user1_token", "N/A", "200", "Returns dashboard data for user 1", "Low", "P0"),
    (66, "/dashboard/summary", "GET", "Authorization", "Valid token but user doesn't exist in DB", "Bearer: valid_token_deleted_user", "N/A", "404/401", "User not found or token invalid", "Medium", "P0"),
    (67, "/dashboard/summary", "GET", "Token Tampering", "JWT with modified user_id claim", "Bearer: tampered_token", "N/A", "401", "Token signature invalid", "High", "P0"),
    (68, "/dashboard/summary", "GET", "Token Tampering", "JWT with role claim added", "Bearer: token_with_admin_role", "N/A", "401", "Signature invalid", "High", "P0"),
    (69, "/dashboard/summary", "GET", "Rate Limiting", "Multiple rapid requests from same token", "Bearer: valid_token", "N/A", "200/429", "Should implement rate limiting", "Medium", "P1"),
    (70, "/dashboard/summary", "GET", "Response Validation", "Check response includes required fields", "Bearer: valid_token", "N/A", "200", "Response includes risk_score, alerts, trends", "Low", "P0"),

    # GET /risk/analysis - 10 tests
    (71, "/risk/analysis", "GET", "Authentication", "Missing Bearer token", "Bearer", "N/A", "401", "Unauthorized", "High", "P0"),
    (72, "/risk/analysis", "GET", "Authentication", "Invalid Bearer token format", "Bearer: abc123", "N/A", "401", "Unauthorized", "High", "P0"),
    (73, "/risk/analysis", "GET", "Authentication", "Expired token", "Bearer: expired_jwt", "N/A", "401", "Unauthorized", "High", "P0"),
    (74, "/risk/analysis", "GET", "Authorization", "Token from different user", "Bearer: user2_token", "N/A", "200", "Returns user2's risk analysis", "Low", "P0"),
    (75, "/risk/analysis", "GET", "Happy Path", "Valid token with financial data", "Bearer: valid_token", "N/A", "200", "Returns risk factors and suggestions", "Low", "P0"),
    (76, "/risk/analysis", "GET", "Edge Case", "Valid token but no financial data", "Bearer: new_user_token", "N/A", "200", "Returns 0 values or defaults", "Low", "P1"),
    (77, "/risk/analysis", "GET", "Token Tampering", "Modified JWT claims", "Bearer: tampered_token", "N/A", "401", "Signature verification fails", "High", "P0"),
    (78, "/risk/analysis", "GET", "Rate Limiting", "10 requests in rapid succession", "Bearer: valid_token", "N/A", "200/429", "Check for rate limit enforcement", "Medium", "P1"),
    (79, "/risk/analysis", "GET", "Response Validation", "Verify risk calculation accuracy", "Bearer: valid_token", "N/A", "200", "Risk score between 0-100", "Low", "P0"),
    (80, "/risk/analysis", "GET", "Negative Test", "Request with query parameters (not expected)", "Bearer: valid_token", "N/A", "200", "Should ignore unexpected params", "Low", "P2"),

    # GET /forecast/summary - 10 tests
    (81, "/forecast/summary", "GET", "Authentication", "No Authorization header", "None", "N/A", "401", "Missing auth token", "High", "P0"),
    (82, "/forecast/summary", "GET", "Authentication", "Bearer token with wrong format", "Bearer: token", "N/A", "401", "Invalid token format", "High", "P0"),
    (83, "/forecast/summary", "GET", "Authentication", "Empty Bearer token", "Bearer: ", "N/A", "401", "Empty token", "High", "P0"),
    (84, "/forecast/summary", "GET", "Happy Path", "Valid JWT from authenticated user", "Bearer: valid_user1_token", "N/A", "200", "Returns 3/6/9 month forecasts", "Low", "P0"),
    (85, "/forecast/summary", "GET", "Authorization", "Valid token but from deleted user", "Bearer: deleted_user_token", "N/A", "404/401", "User not found", "Medium", "P0"),
    (86, "/forecast/summary", "GET", "Edge Case", "User with zero income", "Bearer: zero_income_user_token", "N/A", "200", "Should handle gracefully", "Low", "P1"),
    (87, "/forecast/summary", "GET", "Edge Case", "User with negative surplus", "Bearer: negative_surplus_token", "N/A", "200", "Should calculate correctly", "Low", "P1"),
    (88, "/forecast/summary", "GET", "Token Tampering", "JWT with forged exp claim", "Bearer: tampered_exp_token", "N/A", "401", "Signature check fails", "High", "P0"),
    (89, "/forecast/summary", "GET", "Performance", "Response time for large dataset", "Bearer: valid_token", "N/A", "200", "Response time < 2 seconds", "Low", "P2"),
    (90, "/forecast/summary", "GET", "Data Integrity", "Check calculations are consistent", "Bearer: valid_token", "N/A", "200", "Chart scores match projection data", "Low", "P0"),

    # GET /recommendations/summary - 10 tests
    (91, "/recommendations/summary", "GET", "Authentication", "Missing Authorization header", "None", "N/A", "401", "Unauthorized error", "High", "P0"),
    (92, "/recommendations/summary", "GET", "Authentication", "Bearer with invalid format", "Bearer invalid", "N/A", "401", "Unauthorized error", "High", "P0"),
    (93, "/recommendations/summary", "GET", "Authentication", "Bearer token is null", "Bearer: null", "N/A", "401", "Unauthorized error", "High", "P0"),
    (94, "/recommendations/summary", "GET", "Happy Path", "Valid authenticated user", "Bearer: valid_token", "N/A", "200", "Returns recommendations and actions", "Low", "P0"),
    (95, "/recommendations/summary", "GET", "Authorization", "User account suspended/deleted", "Bearer: suspended_user_token", "N/A", "404/401", "User not found or access denied", "Medium", "P0"),
    (96, "/recommendations/summary", "GET", "Edge Case", "User with perfect financial health", "Bearer: perfect_user_token", "N/A", "200", "Returns baseline recommendations", "Low", "P1"),
    (97, "/recommendations/summary", "GET", "Edge Case", "User with critical risk score", "Bearer: critical_user_token", "N/A", "200", "Returns urgent recommendations", "Low", "P1"),
    (98, "/recommendations/summary", "GET", "Token Tampering", "JWT with modified claims", "Bearer: modified_token", "N/A", "401", "Signature verification fails", "High", "P0"),
    (99, "/recommendations/summary", "GET", "Response Validation", "Check all recommendation fields present", "Bearer: valid_token", "N/A", "200", "Response has all required fields", "Low", "P0"),
    (100, "/recommendations/summary", "GET", "Rate Limiting", "Burst of 15 requests", "Bearer: valid_token", "N/A", "200/429", "Rate limit should be enforced", "Medium", "P1"),

    # GET /profile/me - 10 tests
    (101, "/profile/me", "GET", "Authentication", "No Bearer token", "None", "N/A", "401", "Unauthorized", "High", "P0"),
    (102, "/profile/me", "GET", "Authentication", "Malformed Bearer", "Bearer: bad", "N/A", "401", "Unauthorized", "High", "P0"),
    (103, "/profile/me", "GET", "Authentication", "Expired JWT", "Bearer: expired", "N/A", "401", "Token expired", "High", "P0"),
    (104, "/profile/me", "GET", "Happy Path", "Valid user token", "Bearer: user1_token", "N/A", "200", "Returns user profile data", "Low", "P0"),
    (105, "/profile/me", "GET", "Authorization", "Token from deleted user", "Bearer: deleted_user_token", "N/A", "404", "User not found", "Medium", "P0"),
    (106, "/profile/me", "GET", "Data Validation", "Check all profile fields returned", "Bearer: valid_token", "N/A", "200", "Response includes id, name, email, mobile", "Low", "P0"),
    (107, "/profile/me", "GET", "Token Tampering", "Modified user_id in JWT", "Bearer: tampered_id", "N/A", "401", "Signature invalid", "High", "P0"),
    (108, "/profile/me", "GET", "Rate Limiting", "20 rapid requests", "Bearer: valid_token", "N/A", "200/429", "Should rate limit", "Medium", "P1"),
    (109, "/profile/me", "GET", "Privacy", "Check sensitive data not exposed", "Bearer: valid_token", "N/A", "200", "Password hash not in response", "High", "P0"),
    (110, "/profile/me", "GET", "Edge Case", "User with null/empty fields", "Bearer: incomplete_user_token", "N/A", "200", "Handles null fields gracefully", "Low", "P2"),

    # PUT /profile/update - 5 tests
    (111, "/profile/update", "PUT", "Authentication", "No Bearer token", "None", '{"full_name":"Updated Name","mobile":"1234567890"}', "401", "Unauthorized", "High", "P0"),
    (112, "/profile/update", "PUT", "Input Validation", "Update with valid data", "Bearer: valid_token", '{"full_name":"New Name","mobile":"9876543210"}', "200", "Profile updated successfully", "Low", "P0"),
    (113, "/profile/update", "PUT", "Input Validation", "Update with empty full_name", "Bearer: valid_token", '{"full_name":"","mobile":"9876543210"}', "422", "Validation error", "Low", "P1"),
    (114, "/profile/update", "PUT", "SQL Injection", "SQL injection in full_name", "Bearer: valid_token", '{"full_name":"Name\'; DROP TABLE--","mobile":"9876543210"}', "422", "Sanitized or rejected", "High", "P0"),
    (115, "/profile/update", "PUT", "Authorization", "Update different user profile", "Bearer: user1_token", '{"full_name":"Hacked","mobile":"0000000000"}', "403", "Forbidden", "Critical", "P0"),

    # PUT /profile/change-password - 5 tests
    (116, "/profile/change-password", "PUT", "Authentication", "Missing Bearer token", "None", '{"current_password":"oldpass","new_password":"newpass123"}', "401", "Unauthorized", "High", "P0"),
    (117, "/profile/change-password", "PUT", "Happy Path", "Valid password change", "Bearer: valid_token", '{"current_password":"correct_password","new_password":"NewPass123!"}', "200", "Password changed successfully", "Low", "P0"),
    (118, "/profile/change-password", "PUT", "Input Validation", "Wrong current password", "Bearer: valid_token", '{"current_password":"wrong_pass","new_password":"NewPass123!"}', "400", "Current password incorrect", "Low", "P0"),
    (119, "/profile/change-password", "PUT", "Input Validation", "New password too weak", "Bearer: valid_token", '{"current_password":"correct_pass","new_password":"weak"}', "422", "Password validation error", "Medium", "P1"),
    (120, "/profile/change-password", "PUT", "Authorization", "Attempt to change other user password", "Bearer: user1_token", '{"current_password":"user2_pass","new_password":"hacked123"}', "403", "Forbidden", "Critical", "P0"),
]

# Add test cases to worksheet
row_num = 2
for test in test_cases:
    test_id, endpoint, method, category, desc, auth, payload, expected_status, expected_behavior, risk, priority = test
    
    ws.append([
        test_id,
        endpoint,
        method,
        category,
        desc,
        auth,
        payload,
        expected_status,
        expected_behavior,
        risk,
        priority
    ])
    
    # Apply alternating row color
    if row_num % 2 == 0:
        for col in range(1, len(headers) + 1):
            ws.cell(row=row_num, column=col).fill = alt_fill
    
    # Apply borders and alignment
    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.border = border
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    
    row_num += 1

# Freeze header row
ws.freeze_panes = "A2"

# Save workbook
file_path = r"c:\Users\arunt\Downloads\finguard (1)\finguard\FINGUARD_API_TEST_CASES_FIXED.xlsx"
wb.save(file_path)
print(f"✓ Excel file created: {file_path}")
print(f"✓ Total test cases: 120")
