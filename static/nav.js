document.currentScript.insertAdjacentHTML('beforebegin', `
    <div class="sidebar">
        <div class="sidebar-header">
            <span>IVIRA</span>
        </div>
        <div class="sidebar-content">
            <details class="sidebar-group" open>
                <summary class="nav-group-title">Pages</summary>
                <a class="nav-item" href="#" data-command="root">root</a>
                <a class="nav-item" href="#" data-command="worlds">worlds</a>
                <a class="nav-item" href="#" data-command="logs">logs</a>
            </details>
            <details class="sidebar-group">
                <summary class="nav-group-title">System</summary>
                <a class="nav-item" href="#" data-command="help">help</a>
                <a class="nav-item" href="#" data-command="about">about</a>
                <a class="nav-item" href="#" data-command="todo">todo</a>
                <a class="nav-item" href="#" data-command="misc">misc</a>
                <a class="nav-item" href="#" data-command="changelog">changelog</a>
                <a class="nav-item" href="#" data-command="theme">dark mode</a>
            </details>
        </div>
        <div class="sidebar-footer">
            <span>nyxbitten</span><br>
            <span id="site-version"></span> © 2026
        </div>
    </div>
`);

function openSection(tabId) {
    if (document.getElementById(tabId)) {
        navigate(tabId);
        if (window.location.search) {
            history.replaceState(null, '', window.location.pathname);
        }
    } else {
        sessionStorage.setItem('skipLoad', '1');
        sessionStorage.setItem('openTab', tabId);
        window.location.href = '/';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    let tabId = sessionStorage.getItem('openTab');
    sessionStorage.removeItem('openTab');
    if (!tabId) {
        tabId = new URLSearchParams(window.location.search).get('tab');
    }
    const tab = document.getElementById(tabId);
    if (tab && tab.classList.contains('tab-content')) {
        navigate(tab.id);
    }
});