export const API_BASE_URL = "http://localhost:5000/"

export const USER_ENDPOINTS = {
    CREATE_USER: "user/create_user",
    CHECK_USER: "user/check_user",
    LOGIN: "user/login",
    LOGOUT: "user/logout",
    ME: "user/me"
} as const

export const RECIPE_ENDPOINTS = {
    GET_RECIPES: "recipe/get_recipes",
    GET_RECIPE: (id: number) => `recipe/get_recipe/${id}`,
    HIDE_RECIPE: (id: number) => `recipe/hide_recipe/${id}`,
    ADD_RECIPE: "recipe/add_recipe"
} as const
