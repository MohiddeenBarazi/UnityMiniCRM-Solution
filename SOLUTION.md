# Solution: Notes & Activity Timeline Feature

## 1. Feature Choice & Rationale
For this assessment, I chose to implement a **Notes & Activity Timeline** feature.

### Why this feature?
While the base CRM allowed creating Contacts and Deals, it lacked a way to track the *history* of interactions. A static "Notes" text field (which existed in the legacy model but was unused in the UI) is insufficient for a modern CRM. Sales professionals need to answer questions like:
*   *"When was the last time we spoke to this client?"*
*   *"Who on my team updated this deal last?"*
*   *"What is the chronological story of this relationship?"*

This feature adds high value by transforming static records into dynamic, collaborative histories.

---

## 2. Technical Approach

### Backend (Django REST Framework)
I implemented a relational approach to ensure data integrity and scalability.

*   **New Model (`Note`):** Created a dedicated model linked via Foreign Keys to `Contact`, `Deal`, and `Company`. This allows a single note structure to be polymorphic-style (attachable to any entity).
*   **ViewSet & Filtering:** Implemented a `NoteViewSet` with a custom `get_queryset` method. This efficiently filters notes by parent ID (e.g., `?contact_id=5`) directly at the database level, ensuring performance and data isolation.
*   **Security:** Overrode `perform_create` to automatically attribute the note to the authenticated user (`request.user`). This prevents client-side tampering with authorship.
*   **Serializer:** Added a read-only `created_by_name` field to simplify frontend rendering, avoiding the need for extra API lookups.

### Frontend (Vue.js + Vuetify)
I focused on **Component Reusability** and **Separation of Concerns**.

*   **Reusable Component (`NotesTimeline.vue`):** Instead of duplicating logic in multiple views, I built a standalone "Timeline Widget". It accepts `contactId` or `dealId` as props and manages its own fetching, loading, and creating logic.
*   **API Service Layer:** Extended `services/api.js` to handle all HTTP communication for notes, keeping the UI components clean and focused on presentation.
*   **Integration:** Seamlessly injected the component into the "Edit" dialogs of both `ContactsView` and `DealsView`, appearing only when editing existing records.

---

## 3. Implementation Details

### Database Schema
```python
class Note(models.Model):
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, ...)
    contact = models.ForeignKey(Contact, null=True, ...)
    deal = models.ForeignKey(Deal, null=True, ...)
    company = models.ForeignKey(Company, null=True, ...)
```

### API Endpoints
*   `GET /api/notes/?contact_id=X` - Fetch timeline for a contact
*   `POST /api/notes/` - Create a new note
*   `PUT /api/notes/:id/` - Update a note
*   `DELETE /api/notes/:id/` - Delete a note

---

## 4. Testing Strategy
I wrote **8 meaningful tests** in `backend/tasks/tests.py` covering positive, negative, and security scenarios:

1.  **Creation:** Verifies a note is saved and linked to the correct contact.
2.  **Filtering:** Ensures fetching notes for "Contact A" does *not* return notes for "Contact B".
3.  **Security:** Verifies unauthenticated users cannot post notes.
4.  **Data Integrity:** Verifies empty notes are rejected (`400 Bad Request`).
5.  **Multi-Linking:** Verifies notes can be attached to Deals as well as Contacts.
6.  **Update/Delete:** Verifies full CRUD lifecycle.

To run the tests:
```bash
python backend/manage.py test tasks
```

---

## 5. Setup Instructions

### Prerequisites
*   Python 3.8+
*   Node.js 18+

### Steps
1.  **Backend Setup:**
    ```bash
    cd backend
    # Activate your virtual environment
    # source venv/bin/activate  (Mac/Linux)
    # venv\Scripts\activate     (Windows)
    
    # Run Migrations (Critical for the new Note model)
    python manage.py makemigrations
    python manage.py migrate
    
    # Run Server
    python manage.py runserver
    ```

2.  **Frontend Setup:**
    ```bash
    cd frontend
    npm install
    npm run dev
    ```

3.  **Access:**
    *   Open `http://localhost:5173`
    *   Login: `demo` / `demo123`
    *   Navigate to **Contacts**, click the **Edit (Pencil)** icon, and test the new Timeline feature!
