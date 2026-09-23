// Microsoft Authentication Library (MSAL) Configuration
// For Grambling State University (@gram.edu) accounts

const msalConfig = {
    auth: {
        clientId: "YOUR_CLIENT_ID_HERE", // Register app at https://portal.azure.com
        authority: "https://login.microsoftonline.com/common",
        redirectUri: window.location.origin + "/auth/microsoft/callback"
    },
    cache: {
        cacheLocation: "sessionStorage",
        storeAuthStateInCookie: false
    }
};

const loginRequest = {
    scopes: ["User.Read", "email", "profile"]
};

let msalInstance;

// Initialize MSAL
function initializeMSAL() {
    msalInstance = new msal.PublicClientApplication(msalConfig);
    return msalInstance.initialize();
}

// Sign in with Microsoft
async function signInWithMicrosoft() {
    try {
        // Show loading state
        const button = document.getElementById('microsoft-login-btn');
        if (button) {
            button.disabled = true;
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Signing in...';
        }

        // Attempt silent sign-in first
        const accounts = msalInstance.getAllAccounts();
        if (accounts.length > 0) {
            const silentRequest = {
                ...loginRequest,
                account: accounts[0]
            };

            try {
                const response = await msalInstance.acquireTokenSilent(silentRequest);
                await handleLoginSuccess(response);
                return;
            } catch (silentError) {
                console.log('Silent token acquisition failed, using popup');
            }
        }

        // Popup sign-in
        const response = await msalInstance.loginPopup(loginRequest);
        await handleLoginSuccess(response);

    } catch (error) {
        console.error('Microsoft login error:', error);
        handleLoginError(error);
    }
}

// Handle successful login
async function handleLoginSuccess(response) {
    try {
        const account = response.account;

        // Validate email domain
        if (!account.username.endsWith('@gram.edu')) {
            throw new Error('Please use your Grambling State University email (@gram.edu)');
        }

        // Send token to backend for verification
        const backendResponse = await fetch('/auth/microsoft/verify', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                accessToken: response.accessToken,
                idToken: response.idToken,
                account: {
                    username: account.username,
                    name: account.name
                }
            })
        });

        if (!backendResponse.ok) {
            throw new Error('Authentication failed');
        }

        const data = await backendResponse.json();

        // Redirect based on role
        if (data.role === 'driver') {
            window.location.href = '/app/drive';
        } else {
            window.location.href = '/app/welcome';
        }

    } catch (error) {
        console.error('Login handling error:', error);
        handleLoginError(error);
    }
}

// Handle login errors
function handleLoginError(error) {
    const button = document.getElementById('microsoft-login-btn');
    if (button) {
        button.disabled = false;
        button.innerHTML = '<img src="https://docs.microsoft.com/en-us/azure/active-directory/develop/media/howto-add-branding-in-azure-ad-apps/ms-symbollockup_mssymbol_19.svg" alt="Microsoft"> Sign in with Microsoft';
    }

    // Show error message
    const errorDiv = document.getElementById('login-error');
    if (errorDiv) {
        errorDiv.textContent = error.message || 'Login failed. Please try again.';
        errorDiv.style.display = 'block';

        // Auto-hide after 5 seconds
        setTimeout(() => {
            errorDiv.style.display = 'none';
        }, 5000);
    } else {
        alert(error.message || 'Login failed. Please try again.');
    }
}

// Sign out
async function signOut() {
    try {
        const accounts = msalInstance.getAllAccounts();
        if (accounts.length > 0) {
            await msalInstance.logoutPopup({
                account: accounts[0]
            });
        }

        // Clear backend session
        await fetch('/auth/logout', { method: 'POST' });

        window.location.href = '/app/landing';
    } catch (error) {
        console.error('Logout error:', error);
    }
}

// Initialize on page load
if (typeof msal !== 'undefined') {
    initializeMSAL().catch(console.error);
}
