export interface basicRecipeInformation{
    name: string
    id: number
}

export interface fullRecipeInformation{
    name: string,
    id: number,
    user_id: number,
    description: string
}

export interface RecipeDraft {
    name: string
    description: string
    ingredients: Array<{
        name: string
        quantity: string
    }>
    instructions: string[]
    images: File[]
}