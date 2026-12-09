// Firebase web config for sign-in. These values are public by design (they identify the project;
// they are not passwords). Used by the browser (/account.js) and by the server to check sign-in tokens.
const FIREBASE_CONFIG = {
  apiKey: 'AIzaSyBf7tRAAnBNHxvhllXNlxdciNL9HgEGE6A',
  authDomain: 'kenndoesdev-games.firebaseapp.com',
  projectId: 'kenndoesdev-games',
  storageBucket: 'kenndoesdev-games.firebasestorage.app',
  messagingSenderId: '798400771331',
  appId: '1:798400771331:web:e4b773cdf148cef1322536',
};
if (typeof module !== 'undefined') module.exports = FIREBASE_CONFIG; else window.FIREBASE_CONFIG = FIREBASE_CONFIG;
