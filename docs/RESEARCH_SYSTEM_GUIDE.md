## Research Data Management System Guide

## Overview

This document describes the enhanced research data management system for your pick-your-own organic market garden. The system is designed to help you:

1.  **Organize research** from podcasts, videos, books, and online sources
2.  **Link research to plants** (both annual and perennial)
3.  **Integrate with John Kempf's CPOI** (Critical Points of Influence)
4.  **Create SGOPs** (Standard Growing Operating Procedures) for each plant
5.  **Search and synthesize** knowledge across all your data

## Data Model Architecture

### Research App Models

| Model | Purpose |
| --- | --- |
| **ResearchTag** | Flexible tagging system (topics, techniques, minerals, pests, etc.) |
| **ResearchAuthor** | Track experts like John Kempf, Elaine Ingham, etc. |
| **ResearchCategory** | Hierarchical categories for organization |
| **ResearchSource** | Sources (podcasts, videos, books, YouTube, etc.) |
| **ResearchEntry** | Main research content with plant/CPOI linkages |
| **ResearchTranscript** | Whisper transcripts from audio/video |
| **ResearchKnowledgeSynthesis** | Synthesized knowledge from multiple sources |

### SGOP Models (in sops app)

| Model | Purpose |
| --- | --- |
| **StandardGrowingProcedure** | Complete growing guide for a plant |
| **SGOPPhase** | Lifecycle phases linked to CPOI stages |
| **SGOPStep** | Individual steps within each phase |
| **SGOPMineralApplication** | Mineral timing tied to CPOI |
| **SGOPResearchLink** | Links research entries to SGOP phases/steps |

## Workflow: From Research to SGOP

```plaintext
1. Capture Research
   ├── Import Whisper transcripts → ResearchTranscript
   ├── Create ResearchEntry with key takeaways
   └── Tag with ResearchTag (minerals, techniques, etc.)

2. Link to Plants/CPOI
   ├── Associate with Plants or PerennialPlants
   ├── Link to CPOI plant types and stages
   └── Mark applicability (general vs plant-specific)

3. Synthesize Knowledge
   ├── Create ResearchKnowledgeSynthesis
   ├── Combine insights from multiple entries
   └── Define action items

4. Build SGOP
   ├── Create StandardGrowingProcedure for plant
   ├── Add SGOPPhases aligned with CPOI stages
   ├── Add SGOPSteps with detailed instructions
   ├── Add SGOPMineralApplication records
   └── Link supporting research via SGOPResearchLink
```

## Search & Indexing Software Recommendations

### Option 1: PostgreSQL Full-Text Search (Recommended for Start)

**Best for:** Getting started quickly, already using PostgreSQL

Django's built-in PostgreSQL full-text search is powerful and requires no additional infrastructure:

```python
# Example search across research entries
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank

def search_research(query):
    search_vector = SearchVector('title', weight='A') + \
                   SearchVector('content', weight='B') + \
                   SearchVector('summary', weight='C') + \
                   SearchVector('key_takeaways', weight='C')
    search_query = SearchQuery(query)

    return ResearchEntry.objects.annotate(
        search=search_vector,
        rank=SearchRank(search_vector, search_query)
    ).filter(search=search_query).order_by('-rank')
```

**Pros:**

*   No additional software to install
*   Already integrated with Django
*   Good for moderate data volumes
*   Supports stemming, ranking, and highlighting

**Cons:**

*   Limited for very large datasets
*   No semantic/AI search capabilities

### Option 2: Meilisearch (Recommended for Advanced Search)

**Best for:** Fast, typo-tolerant search with faceted filtering

**Website:** https://www.meilisearch.com/

```plaintext
# Install via Docker
docker run -p 7700:7700 getmeili/meilisearch:latest

# Django integration
pip install meilisearch
```

**Features:**

*   Instant search (\< 50ms)
*   Typo tolerance (great for technical terms)
*   Faceted search (filter by author, plant, tag)
*   Easy Django integration
*   Self-hosted, free

**Pros:**

*   Very fast
*   Easy to set up
*   Great for transcripts and long documents
*   Supports filtering by tags, plants, etc.

### Option 3: Typesense (Alternative to Meilisearch)

**Best for:** Similar to Meilisearch, with geosearch capabilities

**Website:** https://typesense.org/

```plaintext
# Install via Docker
docker run -p 8108:8108 typesense/typesense:latest
```

**Pros:**

*   Fast, typo-tolerant search
*   Good documentation
*   Self-hosted, free

### Option 4: Elasticsearch/OpenSearch (Enterprise Scale)

**Best for:** Very large datasets, complex analytics

**Note:** Only consider if you have 100,000+ documents or need advanced analytics.

```plaintext
pip install django-elasticsearch-dsl
```

**Pros:**

*   Extremely powerful
*   Full-text + structured search
*   Analytics capabilities

**Cons:**

*   Complex setup
*   Resource-intensive
*   Overkill for most use cases

### Option 5: AI-Powered Semantic Search (Future Enhancement)

**Best for:** Finding conceptually related content, not just keyword matches

**Options:**

1.  **ChromaDB** - Local vector database, easy to use
2.  **Qdrant** - Fast vector search, self-hosted
3.  **Weaviate** - Full-featured, supports hybrid search

```plaintext
pip install chromadb sentence-transformers
```

**Example Workflow:**

```python
# Generate embeddings for research content
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

# Store in ChromaDB for semantic search
import chromadb
client = chromadb.Client()
collection = client.create_collection("research")

# Query: "How to improve calcium uptake in tomatoes"
# Returns conceptually related content even without exact keyword matches
```

**Pros:**

*   Finds related content semantically
*   Great for "I remember reading about..." queries
*   Can find connections you didn't know existed

**Cons:**

*   Requires GPU for best performance (or cloud API)
*   More complex setup

## Recommended Implementation Path

### Phase 1: Immediate (PostgreSQL)

1.  Run migrations for new models
2.  Use Django's built-in search
3.  Add search view to research app

### Phase 2: Short-term (Meilisearch)

1.  Install Meilisearch via Docker
2.  Index ResearchEntry, ResearchTranscript
3.  Add faceted search by plant, tag, author

### Phase 3: Future (Semantic Search)

1.  Add ChromaDB for vector storage
2.  Generate embeddings on save
3.  Add "Find similar research" feature

## Database Migrations

After implementing these changes, run:

```plaintext
cd /home/bill/devai/upickmanagement
source venv/bin/activate
python manage.py makemigrations research sops
python manage.py migrate
```

## Key Authors to Add

Consider pre-populating the ResearchAuthor model with these experts:

| Name | Organization | Expertise |
| --- | --- | --- |
| John Kempf | Advancing Eco Agriculture | Plant Nutrition, CPOI |
| Elaine Ingham | Soil Food Web | Soil Science |
| Dan Kittredge | Bionutrient Food Association | Regenerative |
| Gabe Brown | Brown's Ranch | Regenerative |
| Curtis Stone | The Urban Farmer | Market Garden |
| Jean-Martin Fortier | The Market Gardener | Market Garden |
| Ben Hartman | The Lean Farm | Market Garden |
| Dr. Carey Reams | RBTI | Plant Nutrition |

## Suggested Categories

Pre-populate ResearchCategory with:

*   **Soil Health**
    *   Soil Biology
    *   Soil Chemistry
    *   Soil Testing
*   **Plant Nutrition**
    *   Foliar Feeding
    *   Mineral Balance
    *   CPOI Timing
*   **Pest Management**
    *   Prevention
    *   Organic Controls
*   **Disease Management**
    *   Prevention
    *   Treatment
*   **Growing Techniques**
    *   Seed Starting
    *   Transplanting
    *   Pruning
*   **Harvest & Post-Harvest**
*   **Season Extension**
*   **Cover Crops**
*   **Perennial Management**

## Suggested Tags

Pre-populate ResearchTag with:

**Minerals:**

*   Calcium, Boron, Zinc, Manganese, Copper, Iron, Molybdenum, Phosphorus, Potassium, Nitrogen, Magnesium, Sulfur

**Techniques:**

*   Foliar spray, Seed treatment, Soil drench, Fertigation

**Growth Stages:**

*   Germination, Vegetative, Flowering, Fruit set, Ripening

**Topics:**

*   Brix, Photosynthesis, Plant immunity, Pest resistance, Disease resistance, Sugar production

## Next Steps

1.  **Run migrations** to create new database tables
2.  **Pre-populate** authors, categories, and tags
3.  **Start entering research** from your favorite sources
4.  **Link research** to plants and CPOI stages
5.  **Build your first SGOP** for your most important crop

The system will grow with your knowledge base!