import { RECIPE_ENDPOINTS } from '../apiEndpoints'
import { apiClient } from '../apiClient'
import type { ApiResponse } from '@/types/api'
import type { fullRecipeInformation } from '@/types/recipe'

interface HideRecipeResponse {
    id: number
    hidden: boolean
}

export const recipeService = {

    async getRecipes(): Promise<ApiResponse> {
        return await apiClient.getEndpoint(
            RECIPE_ENDPOINTS.GET_RECIPES,
            "include"
        )
    },

    async getRecipe(id: number): Promise<ApiResponse<fullRecipeInformation>> {
        return await apiClient.getEndpoint(
            RECIPE_ENDPOINTS.GET_RECIPE(id),
            "include"
        ) as ApiResponse<fullRecipeInformation>
    },

    async hideRecipe(id: number): Promise<ApiResponse<HideRecipeResponse>> {
        return await apiClient.callEndpoint(
            RECIPE_ENDPOINTS.HIDE_RECIPE(id),
            {},
            "include"
        ) as ApiResponse<HideRecipeResponse>
    }

}