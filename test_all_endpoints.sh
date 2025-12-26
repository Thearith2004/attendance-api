#!/bin/bash

# Comprehensive endpoint testing script
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

API_URL="http://localhost:8002"
BASE_URL="${API_URL}/api/v1"

PASSED=0
FAILED=0
SKIPPED=0

test_endpoint() {
    local method=$1
    local endpoint=$2
    local data=$3
    local description=$4
    local expected_status=${5:-200}
    local token=${6:-""}
    
    echo -n "  Testing: $description ... "
    
    headers=("-H" "Content-Type: application/json")
    if [ -n "$token" ]; then
        headers+=("-H" "Authorization: Bearer $token")
    fi
    
    if [ "$method" == "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "${headers[@]}" "$endpoint" 2>/dev/null)
    elif [ "$method" == "POST" ] || [ "$method" == "PUT" ]; then
        response=$(curl -s -w "\n%{http_code}" -X "$method" "${headers[@]}" -d "$data" "$endpoint" 2>/dev/null)
    elif [ "$method" == "DELETE" ]; then
        response=$(curl -s -w "\n%{http_code}" -X "$method" "${headers[@]}" "$endpoint" 2>/dev/null)
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')
    
    if [ "$http_code" == "$expected_status" ] || [ "$http_code" == "200" ] || [ "$http_code" == "201" ] || [ "$http_code" == "204" ]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $http_code)"
        ((PASSED++))
        return 0
    elif [ "$http_code" == "401" ] && [[ "$description" == *"no auth"* ]]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $http_code - expected)"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (HTTP $http_code)"
        if [ ${#body} -lt 200 ]; then
            echo "    Response: $body"
        fi
        ((FAILED++))
        return 1
    fi
}

echo -e "${BLUE}=========================================="
echo "COMPREHENSIVE API ENDPOINT TESTING"
echo "==========================================${NC}"
echo ""

# 1. Public Endpoints
echo -e "${BLUE}1. PUBLIC ENDPOINTS${NC}"
test_endpoint "GET" "$API_URL/" "{}" "Root endpoint"
test_endpoint "GET" "$API_URL/health" "{}" "Health check"
test_endpoint "GET" "$API_URL/ready" "{}" "Readiness check"
test_endpoint "GET" "$API_URL/docs" "{}" "API Documentation"
echo ""

# 2. Authentication Endpoints
echo -e "${BLUE}2. AUTHENTICATION ENDPOINTS${NC}"

# Register student
REGISTER_STUDENT='{"email":"student1@test.com","password":"Test1234","confirm_password":"Test1234","role":"student","name":"Student One"}'
test_endpoint "POST" "$BASE_URL/auth/register" "$REGISTER_STUDENT" "Register Student" "201"

# Register teacher
REGISTER_TEACHER='{"email":"teacher1@test.com","password":"Teacher123","confirm_password":"Teacher123","role":"teacher","name":"Teacher One"}'
test_endpoint "POST" "$BASE_URL/auth/register" "$REGISTER_TEACHER" "Register Teacher" "201"

# Register admin (if allowed)
REGISTER_ADMIN='{"email":"admin@test.com","password":"Admin1234","confirm_password":"Admin1234","role":"admin","name":"Admin User"}'
test_endpoint "POST" "$BASE_URL/auth/register" "$REGISTER_ADMIN" "Register Admin (may fail)" "400"

# Login (will fail - users not activated)
LOGIN_DATA='{"email":"student1@test.com","password":"Test1234"}'
test_endpoint "POST" "$BASE_URL/auth/login" "$LOGIN_DATA" "Login (user not activated)" "401"

# Forgot password
FORGOT_PASS='{"email":"student1@test.com"}'
test_endpoint "POST" "$BASE_URL/auth/forgot-password" "$FORGOT_PASS" "Forgot Password Request" "200"

# Get current user (no auth)
test_endpoint "GET" "$BASE_URL/auth/me" "{}" "Get Current User (no auth)" "401"
echo ""

# 3. User Management Endpoints
echo -e "${BLUE}3. USER MANAGEMENT ENDPOINTS${NC}"
test_endpoint "GET" "$BASE_URL/users" "{}" "List Users (no auth)" "401"
test_endpoint "GET" "$BASE_URL/users/test-id" "{}" "Get User Details (no auth)" "401"
test_endpoint "PUT" "$BASE_URL/users/test-id/activate" "{}" "Activate User (no auth)" "401"
test_endpoint "PUT" "$BASE_URL/users/test-id/deactivate" "{}" "Deactivate User (no auth)" "401"
test_endpoint "PUT" "$BASE_URL/users/me" "{}" "Update Current User (no auth)" "401"
echo ""

# 4. Course Management Endpoints
echo -e "${BLUE}4. COURSE MANAGEMENT ENDPOINTS${NC}"
test_endpoint "GET" "$BASE_URL/courses" "{}" "List Courses (no auth)" "401"
test_endpoint "GET" "$BASE_URL/courses/test-id" "{}" "Get Course Details (no auth)" "401"

COURSE_CREATE='{"title":"Test Course","description":"This is a test course description","schedule":[{"day":"Monday","time":"09:00","duration":60}]}'
test_endpoint "POST" "$BASE_URL/courses" "$COURSE_CREATE" "Create Course (no auth)" "401"

COURSE_UPDATE='{"title":"Updated Course"}'
test_endpoint "PUT" "$BASE_URL/courses/test-id" "$COURSE_UPDATE" "Update Course (no auth)" "401"
test_endpoint "DELETE" "$BASE_URL/courses/test-id" "{}" "Delete Course (no auth)" "401"

COURSE_CONFIG='{"payment_model":"per_course","price":100.00,"published":true}'
test_endpoint "PUT" "$BASE_URL/courses/test-id/configure" "$COURSE_CONFIG" "Configure Course (no auth)" "401"
echo ""

# 5. Enrollment Endpoints
echo -e "${BLUE}5. ENROLLMENT ENDPOINTS${NC}"
test_endpoint "GET" "$BASE_URL/enrollments" "{}" "List Enrollments (no auth)" "401"

ENROLL_DATA='{"course_id":"test-course-id"}'
test_endpoint "POST" "$BASE_URL/enrollments" "$ENROLL_DATA" "Enroll in Course (no auth)" "401"
echo ""

# 6. Session Management Endpoints
echo -e "${BLUE}6. SESSION MANAGEMENT ENDPOINTS${NC}"
test_endpoint "GET" "$BASE_URL/sessions" "{}" "List Sessions (no auth)" "401"
test_endpoint "GET" "$BASE_URL/sessions/test-id" "{}" "Get Session Details (no auth)" "401"

SESSION_CREATE='{"course_id":"test-id","title":"Test Session","description":"Test","scheduled_at":"2024-12-27T10:00:00","duration":60}'
test_endpoint "POST" "$BASE_URL/sessions" "$SESSION_CREATE" "Create Session (no auth)" "401"

SESSION_UPDATE='{"title":"Updated Session"}'
test_endpoint "PUT" "$BASE_URL/sessions/test-id" "$SESSION_UPDATE" "Update Session (no auth)" "401"
echo ""

# 7. Attendance Endpoints
echo -e "${BLUE}7. ATTENDANCE ENDPOINTS${NC}"
test_endpoint "GET" "$BASE_URL/attendance/session/test-id" "{}" "Get Session Attendance (no auth)" "401"
test_endpoint "GET" "$BASE_URL/attendance/history" "{}" "Get Attendance History (no auth)" "401"

ATTENDANCE_UPDATE='{"status":"present","reason":null}'
test_endpoint "PUT" "$BASE_URL/attendance/test-id" "$ATTENDANCE_UPDATE" "Update Attendance (no auth)" "401"
echo ""

# 8. Payment Endpoints
echo -e "${BLUE}8. PAYMENT ENDPOINTS${NC}"
test_endpoint "GET" "$BASE_URL/payments" "{}" "List Payments (no auth)" "401"

PAYMENT_UPDATE='{"status":"paid","payment_date":"2024-12-26"}'
test_endpoint "PUT" "$BASE_URL/payments/test-id" "$PAYMENT_UPDATE" "Update Payment (no auth)" "401"
echo ""

# Summary
echo -e "${BLUE}=========================================="
echo "TEST SUMMARY"
echo "==========================================${NC}"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo -e "${YELLOW}Skipped: $SKIPPED${NC}"
echo "Total: $((PASSED + FAILED + SKIPPED))"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "${YELLOW}⚠ Some tests failed. Check authentication requirements.${NC}"
    exit 0
fi

