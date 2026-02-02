from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from .models import Company, Contact, Deal, Task, Note

class NoteTests(APITestCase):
    def setUp(self):
        # Create a user and authenticate
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client.force_authenticate(user=self.user)
        
        # Create a second user for permission testing
        self.other_user = User.objects.create_user(username='otheruser', password='password123')

        # Create a contact to attach notes to
        self.company = Company.objects.create(name='Test Corp', created_by=self.user)
        self.contact = Contact.objects.create(
            first_name='John', 
            last_name='Doe', 
            email='john@example.com',
            company=self.company,
            created_by=self.user
        )
        
        # Create a second contact for filtering tests
        self.contact2 = Contact.objects.create(
            first_name='Jane',
            last_name='Smith',
            email='jane@example.com',
            created_by=self.user
        )

        # Create a Deal for multi-linking tests
        self.deal = Deal.objects.create(
            title='Big Deal',
            amount=10000,
            stage='lead',
            company=self.company,
            created_by=self.user
        )

    def test_create_note(self):
        """Test creating a new note for a contact"""
        url = '/api/notes/'
        data = {
            'content': 'This is a test note.',
            'contact': self.contact.id
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Note.objects.count(), 1)
        self.assertEqual(Note.objects.get().content, 'This is a test note.')
        self.assertEqual(Note.objects.get().contact, self.contact)
        # Check that the user was automatically assigned
        self.assertEqual(Note.objects.get().created_by, self.user)

    def test_get_notes_filtering(self):
        """Test that we only get notes for the specific contact"""
        # Create notes for both contacts
        Note.objects.create(content="Note for John", contact=self.contact, created_by=self.user)
        Note.objects.create(content="Note for Jane", contact=self.contact2, created_by=self.user)

        # Request notes ONLY for John (contact 1)
        url = f'/api/notes/?contact_id={self.contact.id}'
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Should only find 1 note
        self.assertEqual(response.data[0]['content'], "Note for John")

    def test_delete_note(self):
        """Test deleting a note"""
        note = Note.objects.create(content="Delete me", contact=self.contact, created_by=self.user)
        url = f'/api/notes/{note.id}/'
        
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Note.objects.count(), 0)

    def test_create_note_unauthenticated(self):
        """Test that unauthenticated users cannot create notes"""
        self.client.logout()
        url = '/api/notes/'
        data = {
            'content': 'Hacker note',
            'contact': self.contact.id
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_note(self):
        """Test updating an existing note"""
        note = Note.objects.create(content="Original Text", contact=self.contact, created_by=self.user)
        url = f'/api/notes/{note.id}/'
        data = {'content': 'Updated Text', 'contact': self.contact.id}
        
        response = self.client.put(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        note.refresh_from_db()
        self.assertEqual(note.content, 'Updated Text')

    def test_empty_note_validation(self):
        """Test that empty notes cannot be created"""
        url = '/api/notes/'
        data = {'content': '', 'contact': self.contact.id} 
        
        response = self.client.post(url, data)
        
        # Expect 400 Bad Request
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Note.objects.count(), 0)

    def test_note_multi_linking(self):
        """Test creating a note for a Deal instead of a Contact"""
        url = '/api/notes/'
        data = {
            'content': 'Deal related note',
            'deal': self.deal.id  # Linking to Deal, not Contact
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Note.objects.filter(deal=self.deal).count(), 1)
        self.assertEqual(Note.objects.get().content, 'Deal related note')

    def test_unauthorized_user_isolation(self):
        """Test that User B cannot delete User A's note (if we enforced that rule)"""
        # Note: Currently our ViewSet allows any authenticated user to delete.
        # This test documents that behavior OR serves as a placeholder if we add IsOwner permissions later.
        # For now, we will just ensure the other user CAN access the API but we are checking valid access.
        
        self.client.logout()
        self.client.force_authenticate(user=self.other_user)
        
        note = Note.objects.create(content="User A's Note", contact=self.contact, created_by=self.user)
        url = f'/api/notes/{note.id}/'
        
        # Attempt to delete
        response = self.client.delete(url)
        
        # Depending on your desired permission policy:
        # If any user can delete: HTTP 204
        # If only owner can delete: HTTP 403
        # Since we used standard ModelViewSet with IsAuthenticated, they CAN delete.
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
