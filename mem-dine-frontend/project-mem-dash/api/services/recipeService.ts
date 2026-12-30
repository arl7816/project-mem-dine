import { RECIPE_ENDPOINTS } from '../apiEndpoints'
import { apiClient } from '../apiClient'
import type {ApiResponse} from '@/types/api'

export const recipeService = {
    
    async getRecipes(): Promise<ApiResponse>{
        return await apiClient.getEndpoint(
            RECIPE_ENDPOINTS.GET_RECIPES,
            "include"
        )
    }

}