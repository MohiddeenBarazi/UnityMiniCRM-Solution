<script setup>
import { ref, onMounted, watch } from 'vue'
import { crmService } from '../services/api'

// Props allow the parent (ContactsView, DealsView) to pass IDs to this component
const props = defineProps({
  contactId: { type: Number, default: null },
  dealId: { type: Number, default: null },
  companyId: { type: Number, default: null }
})

const notes = ref([])       
const newNote = ref('')     
const loading = ref(false)  

const loadNotes = async () => {
  loading.value = true
  try {
    const params = {}
    if (props.contactId) params.contact_id = props.contactId
    if (props.dealId) params.deal_id = props.dealId
    if (props.companyId) params.company_id = props.companyId
    
    notes.value = await crmService.getNotes(params)
  } catch (error) {
    console.error('Failed to load notes:', error)
  } finally {
    loading.value = false
  }
}


const addNote = async () => {
  if (!newNote.value.trim()) return 
  
  try {
    const data = {
      content: newNote.value,
      contact: props.contactId,
      deal: props.dealId,
      company: props.companyId
    }
    await crmService.createNote(data)
    newNote.value = '' 
    await loadNotes()  
  } catch (error) {
    console.error('Failed to add note:', error)
  }
}

const deleteNote = async (id) => {
  if (confirm('Are you sure you want to delete this note?')) {
    try {
      await crmService.deleteNote(id)
      await loadNotes()
    } catch (error) {
      console.error('Failed to delete note:', error)
    }
  }
}


const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(loadNotes)

watch(() => [props.contactId, props.dealId, props.companyId], loadNotes)
</script>

<template>
  <div class="notes-timeline mt-4">
    <div class="d-flex align-center mb-4">
      <v-icon color="primary" class="mr-2">mdi-history</v-icon>
      <h3 class="text-h6 font-weight-bold">Activity Timeline</h3>
    </div>

    <!-- Input Box -->
    <v-card variant="outlined" class="mb-6 pa-2 bg-grey-lighten-5">
      <v-textarea
        v-model="newNote"
        label="Write an update..."
        placeholder="Type something that happened (e.g., 'Called the client...')"
        variant="solo"
        flat
        rows="2"
        hide-details
        auto-grow
        class="mb-2"
      ></v-textarea>
      <div class="d-flex justify-end">
        <v-btn 
          color="primary" 
          variant="flat"
          @click="addNote" 
          :disabled="!newNote.trim()"
          prepend-icon="mdi-send"
          size="small"
        >
          Post Note
        </v-btn>
      </div>
    </v-card>

    <!-- Loading Spinner -->
    <div v-if="loading" class="text-center py-8">
      <v-progress-circular indeterminate color="primary"></v-progress-circular>
    </div>

    <!-- Timeline list -->
    <div v-else>
      <v-timeline density="compact" side="end" align="start">
        <v-timeline-item
          v-for="note in notes"
          :key="note.id"
          size="x-small"
          dot-color="primary"
        >
          <template v-slot:opposite>
            <span class="text-caption text-grey">{{ formatDate(note.created_at) }}</span>
          </template>

          <v-card class="elevation-1 rounded-lg">
            <v-card-text class="pa-3">
              <div class="d-flex justify-space-between align-start mb-1">
                <span class="text-subtitle-2 font-weight-bold text-primary">
                  {{ note.created_by_name || 'System' }}
                </span>
                <v-btn 
                  icon="mdi-delete-outline" 
                  size="x-small" 
                  variant="text" 
                  color="grey-lighten-1"
                  @click="deleteNote(note.id)"
                ></v-btn>
              </div>
              <div class="text-body-2 note-content">{{ note.content }}</div>
              <div class="text-caption text-grey mt-2 d-sm-none">
                {{ formatDate(note.created_at) }}
              </div>
            </v-card-text>
          </v-card>
        </v-timeline-item>
      </v-timeline>

      <!-- Empty State -->
      <div v-if="notes.length === 0" class="text-center py-8 bg-grey-lighten-4 rounded border-dashed">
        <v-icon size="48" color="grey-lighten-1" class="mb-2">mdi-note-text-outline</v-icon>
        <p class="text-body-2 text-grey">No history recorded yet.</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.notes-timeline {
  border-top: 1px solid #e0e0e0;
  padding-top: 20px;
}

.note-content {
  white-space: pre-wrap;
  line-height: 1.4;
}

.border-dashed {
  border: 2px dashed #e0e0e0;
}
</style>
