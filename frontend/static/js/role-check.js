/**
 * TalentLens – Role & Authentication Check
 * Checks JWT token validity on page load
 */
import { logoutUser } from "./auth.js";

// Page requirements
const adminPages = [
  "/dashboard.html",
  "/candidates.html",
  "/candidate_detail.html",
  "/jobs.html",
];
const authPages = ["/login.html"]; // Pages where logged-in user shouldn't be

export const checkAuthAndRole = () => {
  return new Promise((resolve) => {
    const currentPath = window.location.pathname;
    const token = localStorage.getItem("tl_token");
    const user = localStorage.getItem("tl_user");

    // Check if trying to access auth page while logged in
    if (token && (authPages.includes(currentPath) || currentPath === "/")) {
      window.location.href = "/dashboard.html";
      return;
    }

    // Check if logged in
    if (!token) {
      // User is not signed in
      if (!authPages.includes(currentPath) && currentPath !== "/") {
        window.location.href = "/login.html";
      }
      resolve(null);
      return;
    }

    // Verify token is valid by calling backend
    fetch("/api/admin/me", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then(async (response) => {
        if (response.ok) {
          const userData = await response.json();
          resolve({ user: userData.user.username, role: userData.user.role });
        } else {
          // Token is invalid
          localStorage.removeItem("tl_token");
          localStorage.removeItem("tl_user");
          localStorage.removeItem("tl_role");
          if (!authPages.includes(currentPath) && currentPath !== "/") {
            window.location.href = "/login.html";
          }
          resolve(null);
        }
      })
      .catch((error) => {
        console.error("Error verifying token:", error);
        localStorage.removeItem("tl_token");
        localStorage.removeItem("tl_user");
        localStorage.removeItem("tl_role");
        if (!authPages.includes(currentPath) && currentPath !== "/") {
          window.location.href = "/login.html";
        }
        resolve(null);
      });
  });
};

// Global logout hook
document.addEventListener("DOMContentLoaded", () => {
  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", async () => {
      logoutUser();
    });
  }
});

window.getCurrentUserEmail = () => {
  return localStorage.getItem("tl_user") || "Admin";
};

// Auto-run if not on login page
checkAuthAndRole();
