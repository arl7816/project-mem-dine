
<script setup lang="ts">
import { computed, onMounted, ref, type Ref } from 'vue'
import InfoCard from './InfoCard.vue'
import RecipeDetailsDialog from './RecipeDetailsDialog.vue'
import AddRecipeDialog from './AddRecipeDialog.vue'
import { useRouter } from 'vue-router'
import { userService } from '../../api/services/userService.ts';
import { recipeService } from '../../api/services/recipeService.ts'
import type { JWTDataPacket } from '@/types/user.ts';
import type { basicRecipeInformation, fullRecipeInformation, RecipeDraft } from '@/types/recipe.ts';

const router = useRouter();

const recipes = ref<basicRecipeInformation[]>([])
const searchQuery = ref('')
const recipesLoading = ref(true)
const recipeLoadError = ref('')
const filteredCards = computed(() => {
    const query = searchQuery.value.trim().toLowerCase()
    return recipes.value.filter((recipe) => recipe.name.toLowerCase().includes(query))
})
const selectedRecipe = ref<basicRecipeInformation | null>(null)
const addRecipeDialogOpen = ref(false)
const addRecipeSubmitting = ref(false)
const addRecipeError = ref('')
const addRecipeMessage = ref('')
const userName: Ref<string, string> = ref('Recipes'); 

function handleRecipeDeleted(id: number) {
    recipes.value = recipes.value.filter((recipe) => recipe.id !== id)
    selectedRecipe.value = null
}

async function handleRecipeDraft(draft: RecipeDraft) {
    if (addRecipeSubmitting.value) {
        return
    }

    addRecipeSubmitting.value = true
    addRecipeError.value = ''
    addRecipeMessage.value = ''

    try {
        const response = await recipeService.addRecipe(draft)
        if (response.status !== 'success') {
            console.error('Failed to add recipe:', response)
            addRecipeError.value = 'Unable to save recipe. Please try again.'
            return
        }

        const recipe: fullRecipeInformation = response.data
        recipes.value = [
            { id: recipe.id, name: recipe.name },
            ...recipes.value.filter((existingRecipe) => existingRecipe.id !== recipe.id),
        ]
        searchQuery.value = ''
        addRecipeDialogOpen.value = false
        addRecipeMessage.value = `${recipe.name} was added.`
    } catch (error) {
        console.error('Failed to add recipe:', error)
        addRecipeError.value = 'Unable to save recipe. Please try again.'
    } finally {
        addRecipeSubmitting.value = false
    }
}

onMounted(async () => {
    let response = await userService.me(); 
    
    if (response.status !== "success"){
        return // use default username
    }

    let data = response.data as JWTDataPacket; 
    userName.value = data.username + " Recipes";

})

async function loadRecipes() {
    recipesLoading.value = true
    recipeLoadError.value = ''

    try {
        const response = await recipeService.getRecipes()
        if (response.status !== 'success') {
            console.error('Failed to load recipes:', response)
            recipeLoadError.value = 'Unable to load recipes. Please try again.'
            return
        }

        if (!Array.isArray(response.data)) {
            throw new Error('The recipe response data was not a list.')
        }

        const recipeData = response.data as unknown[]
        recipes.value = recipeData.map((recipe) => recipe as basicRecipeInformation)
    } catch (error) {
        console.error('Failed to load recipes:', error)
        recipeLoadError.value = 'Unable to load recipes. Please try again.'
    } finally {
        recipesLoading.value = false
    }
}

onMounted(loadRecipes)

async function logOut(){
    const response = await userService.logout(); 

    if (response.status = 'success'){
        router.push({
            name: 'login',
            query: {
                accept: 'You have been logged out'
            }
        })   
    }
}

</script>

<template>
    <div class="dashboard-page">
        <header class="header">
            <div class="header-content">
                <div class="header-brand">
                    <div class="brand-mark" aria-hidden="true">M</div>
                    <div>
                        <p class="brand-name">Mem Dine</p>
                        <h1 class="title">{{ userName }}</h1>
                    </div>
                </div>
                <button type="button" class="log-out-button" @click="logOut">
                    Log out
                </button>
            </div>
        </header>

        <main class="main-body">
            <div class="recipe-toolbar">
                <label class="visually-hidden" for="recipe-search">Search recipes</label>
                <input
                    id="recipe-search"
                    v-model="searchQuery"
                    class="recipe-search"
                    type="search"
                    placeholder="Search recipes"
                >
                <button
                    class="add-recipe-button"
                    type="button"
                    @click="addRecipeDialogOpen = true; addRecipeError = ''; addRecipeMessage = ''"
                >
                    Add Recipe
                </button>
            </div>

            <p v-if="addRecipeMessage" class="empty-search" role="status">
                {{ addRecipeMessage }}
            </p>
            <p v-if="recipesLoading" class="empty-search" role="status">
                Loading recipes...
            </p>
            <p v-else-if="recipeLoadError" class="empty-search" role="alert">
                {{ recipeLoadError }}
            </p>
            <p v-else-if="filteredCards.length === 0" class="empty-search">
                No recipes found.
            </p>
            <InfoCard
                v-for="recipe in filteredCards"
                :key="recipe.id"
                :recipe="recipe"
                @select="selectedRecipe = $event"
            />
        </main>

        <RecipeDetailsDialog
            :recipe="selectedRecipe"
            @close="selectedRecipe = null"
            @deleted="handleRecipeDeleted"
        />

        <AddRecipeDialog
            :open="addRecipeDialogOpen"
            :submitting="addRecipeSubmitting"
            :submit-error="addRecipeError"
            @close="addRecipeDialogOpen = false"
            @submit="handleRecipeDraft"
        />

        <footer class="footer">
            <div class="footer-content">
                <span class="footer-brand">Mem Dine</span>
                <span class="footer-note">Your recipes, all in one place.</span>
            </div>
        </footer>
    </div>
</template>


<style scoped>

.main-body{
    box-sizing: border-box;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 8rem), 1fr));
    align-content: start;
    gap: 1rem;
    flex: 1;
    width: min(100%, 76rem);
    min-height: 0;
    margin: 0 auto;
    padding: 2rem 1rem 3rem;
}

.dashboard-page {
    display: flex;
    min-height: 100vh;
    flex-direction: column;
    background: var(--color-white);
}

.recipe-toolbar {
    display: flex;
    grid-column: 1 / -1;
    gap: 0.75rem;
    width: 100%;
}

.visually-hidden {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
}

.recipe-search {
    box-sizing: border-box;
    flex: 1;
    min-width: 0;
    height: 48px;
    padding: 0 0.9rem;
    border: 1.5px solid var(--color-persona-dark);
    border-radius: 8px;
    background: var(--color-white);
    color: var(--color-black);
    font: inherit;
}

.add-recipe-button {
    box-sizing: border-box;
    min-height: 48px;
    padding: 0 1.25rem;
    border: 1.5px solid var(--color-persona-dark);
    border-radius: 100px;
    background: var(--color-white);
    color: var(--color-black);
    font: inherit;
    font-weight: 500;
    white-space: nowrap;
    cursor: pointer;
}

.empty-search {
    grid-column: 1 / -1;
    margin: 0;
}

.title {
    margin: 0;
    color: #1d2939;
    font-size: 1.25rem;
    font-weight: 600;
    line-height: 1.3;
}

.header {
    box-sizing: border-box;
    width: 100%;
    padding: 1rem;
    border-bottom: 1px solid #e5e7eb;
    background: #f9fafb;
}

.header-content {
    display: flex;
    width: min(100%, 76rem);
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    margin: 0 auto;
}

.header-brand {
    display: flex;
    min-width: 0;
    align-items: center;
    gap: 0.8rem;
}

.brand-mark {
    display: grid;
    flex: 0 0 auto;
    width: 2.75rem;
    height: 2.75rem;
    place-items: center;
    border-radius: 0.8rem;
    background: var(--color-persona-dark);
    color: var(--color-white);
    font-size: 1.25rem;
    font-weight: 700;
}

.brand-name {
    margin: 0 0 0.1rem;
    color: #667085;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.footer {
    box-sizing: border-box;
    width: 100%;
    padding: 1.25rem 1rem;
    border-top: 1px solid #e5e7eb;
    background: #f9fafb;
}

.footer-content {
    display: flex;
    width: min(100%, 76rem);
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem 1rem;
    margin: 0 auto;
}

.footer-brand {
    color: #344054;
    font-size: 0.875rem;
    font-weight: 600;
}

.footer-note {
    color: #667085;
    font-size: 0.8rem;
}

.log-out-button {
    box-sizing: border-box;
    flex: 0 0 auto;
    min-height: 2.5rem;
    padding: 0 1rem;
    border: 1px solid #d0d5dd;
    border-radius: 100px;
    background-color: var(--color-white);
    color: #344054;
    font: inherit;
    font-size: 0.875rem;
    font-weight: 500;
    cursor: pointer;
    transition: background-color 150ms ease, border-color 150ms ease;
}

.log-out-button:hover {
    border-color: #98a2b3;
    background: #f2f4f7;
}

</style>
