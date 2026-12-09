// Firebase web config for sign-in. These values are public by design (they identify the project;
// they are not passwords). Used by the browser (/account.js) and by the server to check sign-in tokens.
const FIREBASE_CONFIG = {
  apiKey: '',
  authDomain: '',
  projectId: '',
  appId: '',
};
if (typeof module !== 'undefined') module.exports = FIREBASE_CONFIG; else window.FIREBASE_CONFIG = FIREBASE_CONFIG;
