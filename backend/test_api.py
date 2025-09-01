#!/usr/bin/env python3
"""
API testing script for RAG System
Tests all endpoints to ensure functionality
"""

import requests


BASE_URL = "http://localhost:8000"
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "testpassword123"


def test_auth():
    """Test authentication endpoints"""
    print("🔐 Testing Authentication...")

    # Test registration
    register_data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }

    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    if response.status_code == 200:
        print("✅ Registration successful")
    elif response.status_code == 400 and "already registered" in response.text:
        print("ℹ️  User already exists, continuing...")
    else:
        print(f"❌ Registration failed: {response.text}")
        return None

    # Test login
    login_data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }

    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    if response.status_code == 200:
        token_data = response.json()
        print("✅ Login successful")
        return token_data["access_token"]
    else:
        print(f"❌ Login failed: {response.text}")
        return None


def test_documents(token):
    """Test document endpoints"""
    print("\n📄 Testing Document Management...")

    headers = {"Authorization": f"Bearer {token}"}

    # Test document list (should be empty initially)
    response = requests.get(f"{BASE_URL}/documents/", headers=headers)
    if response.status_code == 200:
        print("✅ Document list retrieved")
        documents = response.json()["documents"]
        print(f"   Found {len(documents)} documents")
    else:
        print(f"❌ Document list failed: {response.text}")
        return None

    # Create a test PDF file
    test_pdf_content = b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n/F1 12 Tf\n72 720 Td\n(Hello World!) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000206 00000 n \ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n299\n%%EOF"

    # Test document upload
    files = {"file": ("test.pdf", test_pdf_content, "application/pdf")}
    response = requests.post(f"{BASE_URL}/documents/upload", headers=headers, files=files)

    if response.status_code == 200:
        print("✅ Document upload successful")
        document = response.json()
        return document["id"]
    else:
        print(f"❌ Document upload failed: {response.text}")
        return None


def test_chat(token, document_id):
    """Test chat endpoints"""
    print("\n💬 Testing Chat System...")

    headers = {"Authorization": f"Bearer {token}"}

    # Create chat session
    session_data = {"document_id": document_id}
    response = requests.post(f"{BASE_URL}/chat/sessions", headers=headers, json=session_data)

    if response.status_code == 200:
        print("✅ Chat session created")
        session = response.json()
        session_id = session["id"]
    else:
        print(f"❌ Chat session creation failed: {response.text}")
        return

    # Send a test message
    message_data = {"content": "What is this document about?"}
    response = requests.post(
        f"{BASE_URL}/chat/sessions/{session_id}/messages",
        headers=headers, 
        json=message_data
    )

    if response.status_code == 200:
        print("✅ Message sent successfully")
        chat_response = response.json()
        print(f"   AI Response: {chat_response['message'][:100]}...")
    else:
        print(f"❌ Message sending failed: {response.text}")


def main():
    """Run all tests"""
    print("🚀 Starting RAG System API Tests\n")

    # Test server availability
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Server is running")
        else:
            print("❌ Server not responding correctly")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. http://localhost:8000")
        return

    # Test authentication
    token = test_auth()
    if not token:
        return

    # Test documents
    document_id = test_documents(token)
    if not document_id:
        print("⚠️  Skipping chat tests due to document upload failure")
        return

    # Test chat (may fail if OpenAI API key not configured)
    try:
        test_chat(token, document_id)
    except Exception as e:
        print(f"⚠️  Chat test failed (likely missing OpenAI API key): {e}")

    print("\n🎉 API testing complete!")
    print("\nNote: Some tests may fail if:")
    print("- PostgreSQL is not running")
    print("- pgvector extension is not installed")
    print("- OpenAI API key is not configured")


if __name__ == "__main__":
    main()
