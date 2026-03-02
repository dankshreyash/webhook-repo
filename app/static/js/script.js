/**
 * GitHub Activity Dashboard Logic
 * Handles real-time polling from the Flask API and renders the latest 10 actions.
 */
async function fetchActions() {
    try {
        const response = await fetch('/webhook/api/actions');
        const actions = await response.json();
        renderActions(actions);
    } catch (error) {
        console.error('Error fetching actions:', error);
    }
}

function renderActions(actions) {
    const list = document.getElementById('actions-list');
    if (actions.length === 0) {
        return;
    }

    list.innerHTML = '';
    actions.forEach(action => {
        const card = document.createElement('div');
        card.className = 'action-card';

        let content = '';
        if (action.action === 'PUSH') {
            content = `"${action.author}" pushed to "${action.to_branch}" on ${action.timestamp}`;
        } else if (action.action === 'PULL_REQUEST') {
            content = `"${action.author}" submitted a pull request from "${action.from_branch}" to "${action.to_branch}" on ${action.timestamp}`;
        } else if (action.action === 'MERGE') {
            content = `"${action.author}" merged branch "${action.from_branch}" to "${action.to_branch}" on ${action.timestamp}`;
        }

        card.innerHTML = `
            <div class="action-header">
                <span class="action-type type-${action.action.toLowerCase()}">${action.action}</span>
                <span class="timestamp">${action.timestamp}</span>
            </div>
            <div class="action-content">${content}</div>
        `;
        list.appendChild(card);
    });
}

// Initial fetch
fetchActions();
// Poll every 15 seconds
setInterval(fetchActions, 15000);
