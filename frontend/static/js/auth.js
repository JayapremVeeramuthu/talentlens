/**
 * TalentLens – JWT Authentication
 * Uses backend JWT tokens instead of Firebase
 */

/**
 * Login user with username and password
 */
export const loginUser = async (username, password, expectedRole = "admin") => {
  try {
    const response = await fetch("/api/admin/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        username: username,
        password: password,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Login failed");
    }

    const data = await response.json();
    const token = data.access_token;

    // Store token and user info
    localStorage.setItem("tl_token", token);
    localStorage.setItem("tl_user", username);
    localStorage.setItem("tl_role", "admin");

    // Redirect to dashboard
    window.location.href = "/dashboard.html";

    return { token, username };
  } catch (error) {
    console.error("Login Error:", error);
    throw error;
  }
};

export const logoutUser = async () => {
  try {
    localStorage.removeItem("tl_token");
    localStorage.removeItem("tl_user");
    localStorage.removeItem("tl_role");
    window.location.href = "/login.html";
  } catch (error) {
    console.error("Logout Error:", error);
    throw error;
  }
};

export const redirectBasedOnRole = (role) => {
  if (role === "admin") {
    window.location.href = "/dashboard.html";
  } else {
    window.location.href = "/login.html";
  }
};

export const getStoredToken = () => {
  return localStorage.getItem("tl_token");
};

export const getStoredUser = () => {
  return localStorage.getItem("tl_user");
};

export const isAuthenticated = () => {
  return !!localStorage.getItem("tl_token");
};
