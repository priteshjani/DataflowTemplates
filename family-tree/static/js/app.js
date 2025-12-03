let persons = [];
let currentPersonId = null;
let personModal, relationModal;

document.addEventListener('DOMContentLoaded', function() {
    personModal = new bootstrap.Modal(document.getElementById('personModal'));
    relationModal = new bootstrap.Modal(document.getElementById('relationModal'));
    loadPersons();
});

function loadPersons() {
    fetch('/api/persons')
        .then(response => response.json())
        .then(data => {
            persons = data;
            renderPersonList();
        });
}

function renderPersonList() {
    const list = document.getElementById('personList');
    list.innerHTML = '';
    persons.forEach(p => {
        const item = document.createElement('a');
        item.className = 'list-group-item list-group-item-action';
        item.textContent = p.name;
        item.onclick = () => selectPerson(p.id);
        if (p.id === currentPersonId) {
            item.classList.add('active');
        }
        list.appendChild(item);
    });
}

function selectPerson(id) {
    currentPersonId = id;
    renderPersonList(); // Update active state

    fetch(`/api/persons/${id}`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('welcomeMessage').style.display = 'none';
            document.getElementById('detailsCard').style.display = 'block';

            document.getElementById('detailName').textContent = data.name;
            document.getElementById('detailDob').textContent = data.dob || 'N/A';
            document.getElementById('detailEmail').textContent = data.email || 'N/A';
            document.getElementById('detailAddress').textContent = data.address || 'N/A';

            const relList = document.getElementById('relationList');
            relList.innerHTML = '';

            if (data.relationships.length === 0) {
                relList.innerHTML = '<li class="list-group-item text-muted">No relationships recorded.</li>';
            } else {
                data.relationships.forEach(rel => {
                    const li = document.createElement('li');
                    li.className = 'list-group-item d-flex justify-content-between align-items-center';

                    // Determine direction
                    let text = '';
                    if (rel.source_id === id) {
                        text = `${rel.relation_type} ${rel.target_name}`;
                    } else {
                        // This assumes symmetric or we just display how they are related.
                        // If A is Parent of B, and we view B, we see "Parent of" from A.
                        // Ideally we should have inverse logic but for now let's show raw data
                        text = `(Related via ${rel.relation_type} from ${rel.source_name})`;
                    }

                    li.textContent = text;

                    const btn = document.createElement('button');
                    btn.className = 'btn btn-sm btn-outline-danger';
                    btn.textContent = 'x';
                    btn.onclick = () => deleteRelationship(rel.id);
                    li.appendChild(btn);

                    relList.appendChild(li);
                });
            }
        });
}

function showAddPersonModal() {
    document.getElementById('personForm').reset();
    document.getElementById('personId').value = '';
    document.getElementById('personModalTitle').textContent = 'Add Person';
    personModal.show();
}

function editCurrentPerson() {
    if (!currentPersonId) return;
    const p = persons.find(x => x.id === currentPersonId);
    if (!p) return;

    document.getElementById('personId').value = p.id;
    document.getElementById('inputName').value = p.name;
    document.getElementById('inputDob').value = p.dob || '';
    document.getElementById('inputEmail').value = p.email || '';
    document.getElementById('inputAddress').value = p.address || '';

    document.getElementById('personModalTitle').textContent = 'Edit Person';
    personModal.show();
}

function savePerson() {
    const id = document.getElementById('personId').value;
    const data = {
        name: document.getElementById('inputName').value,
        dob: document.getElementById('inputDob').value,
        email: document.getElementById('inputEmail').value,
        address: document.getElementById('inputAddress').value
    };

    const method = id ? 'PUT' : 'POST';
    const url = id ? `/api/persons/${id}` : '/api/persons';

    fetch(url, {
        method: method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        personModal.hide();
        loadPersons();
        if (id) selectPerson(parseInt(id)); // Refresh details if editing
    });
}

function deleteCurrentPerson() {
    if (!currentPersonId || !confirm('Are you sure you want to delete this person?')) return;

    fetch(`/api/persons/${currentPersonId}`, { method: 'DELETE' })
        .then(() => {
            currentPersonId = null;
            document.getElementById('detailsCard').style.display = 'none';
            document.getElementById('welcomeMessage').style.display = 'block';
            loadPersons();
        });
}

function showAddRelationModal() {
    if (!currentPersonId) return;

    const targetSelect = document.getElementById('relationTarget');
    targetSelect.innerHTML = '';

    persons.forEach(p => {
        if (p.id !== currentPersonId) {
            const opt = document.createElement('option');
            opt.value = p.id;
            opt.textContent = p.name;
            targetSelect.appendChild(opt);
        }
    });

    if (targetSelect.options.length === 0) {
        alert('No other people to relate to! Add more people first.');
        return;
    }

    relationModal.show();
}

function saveRelationship() {
    const data = {
        source_id: currentPersonId,
        target_id: document.getElementById('relationTarget').value,
        relation_type: document.getElementById('relationType').value
    };

    fetch('/api/relationships', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    })
    .then(response => {
        if (!response.ok) return response.json().then(e => { throw e; });
        return response.json();
    })
    .then(result => {
        relationModal.hide();
        selectPerson(currentPersonId); // Refresh details
    })
    .catch(err => {
        alert('Error: ' + (err.error || 'Failed to add relationship'));
    });
}

function deleteRelationship(id) {
    if (!confirm('Remove this relationship?')) return;

    fetch(`/api/relationships/${id}`, { method: 'DELETE' })
        .then(() => selectPerson(currentPersonId));
}
