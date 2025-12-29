# ChromaDB to Pinecone Migration Guide

## ✅ Migration Complete

All ChromaDB implementations have been successfully migrated to Pinecone.

---

## 🔧 Configuration

### Environment Variables Required

Add to your `.env` file:

```env
PINECONE_API_KEY=your-pinecone-api-key-here
PINECONE_INDEX_NAME=airiskmanagement
```

**Note:** The index name defaults to `"airiskmanagement"` if not specified in env.

---

## 📊 Pinecone Index Configuration

Your Pinecone index should be configured as:
- **Index Name**: `airiskmanagement`
- **Region**: `us-east-1`
- **Dimension**: `1024`
- **Metric**: `cosine` (recommended for similarity search)

---

## 🔄 Changes Made

### 1. **Memory System** (`memory/`)
- ✅ `exact_memory.py` - Now uses Pinecone with namespace "exact"
- ✅ `semantic_memory.py` - Now uses Pinecone with namespace "semantic"
- ✅ `memory_manager.py` - Updated to use Pinecone-based managers

**Key Changes:**
- Uses Pinecone namespaces for isolation (exact vs semantic)
- Stores responses in metadata (Pinecone supports up to 40KB metadata)
- Embeddings are padded to 1024 dimensions for compatibility

### 2. **Feedback System** (`feedback/`)
- ✅ `feedback_collector.py` - Now uses Pinecone with namespace "feedback"

### 3. **Multi-Tenant & RBAC** (`auth/`)
- ✅ `tenant_manager.py` - Now uses Pinecone with namespace "tenants"
- ✅ `rbac.py` - Now uses Pinecone with namespace "users"

---

## 🏗️ Architecture Changes

### Namespace Structure

Pinecone uses namespaces for data isolation:

```
Index: airiskmanagement
├── Namespace: "exact"          # Exact match cache
├── Namespace: "semantic"       # Semantic similarity search
├── Namespace: "feedback"      # Outcome feedback
├── Namespace: "tenants"        # Tenant/organization data
└── Namespace: "users"          # User/RBAC data
```

### Vector Storage Strategy

- **Exact Matches**: Use zero vectors (1024 dims) with metadata filtering
- **Semantic Matches**: Use actual embeddings (padded to 1024 dims)
- **Other Data**: Use zero vectors with metadata for filtering

---

## 📝 Usage Examples

### Initialize Memory Manager

```python
from memory.memory_manager import HybridMemoryManager

# Uses PINECONE_INDEX_NAME from .env or defaults to "airiskmanagement"
memory_manager = HybridMemoryManager()
```

### Custom Index Name

```python
memory_manager = HybridMemoryManager(index_name="my-custom-index")
```

### Store and Retrieve

```python
# Store
memory_manager.store(
    query="AI E-commerce Platform",
    response={"risk_score": 56.0, ...}
)

# Retrieve
response, memory_type = memory_manager.retrieve("AI E-commerce Platform")
# memory_type will be "exact", "semantic", or "none"
```

---

## ⚠️ Important Notes

### 1. **Embedding Dimensions**
- The embedding model (`all-MiniLM-L6-v2`) outputs 384 dimensions
- Pinecone index requires 1024 dimensions
- **Solution**: Embeddings are automatically padded with zeros to 1024 dimensions

### 2. **Metadata Size Limit**
- Pinecone metadata has a 40KB limit per vector
- Responses are stored as JSON strings in metadata
- Large responses may need compression or external storage

### 3. **Namespace Isolation**
- Each data type uses a separate namespace
- This provides logical separation while using the same index
- Multi-tenant can use tenant-specific namespaces

### 4. **Zero Vectors**
- Exact matches and metadata-only storage use zero vectors
- This is efficient for Pinecone (no actual similarity computation needed)
- Filtering is done via metadata queries

---

## 🚀 Migration Steps

1. **Install Pinecone Client**
   ```bash
   pip install pinecone-client>=3.0.0
   ```

2. **Update .env File**
   ```env
   PINECONE_API_KEY=your-api-key
   PINECONE_INDEX_NAME=airiskmanagement
   ```

3. **Create Pinecone Index** (if not exists)
   - Go to Pinecone Console
   - Create index: `airiskmanagement`
   - Dimension: `1024`
   - Metric: `cosine`
   - Region: `us-east-1`

4. **Test Connection**
   ```python
   from memory.memory_manager import HybridMemoryManager
   memory = HybridMemoryManager()
   # Should connect successfully
   ```

---

## 🔍 Verification

### Check if Migration Worked

```python
from memory.memory_manager import HybridMemoryManager

# Initialize
memory = HybridMemoryManager()

# Test store
memory.store("test query", {"test": "data"})

# Test retrieve
response, mem_type = memory.retrieve("test query")
print(f"Retrieved: {response}, Type: {mem_type}")

# Check stats
stats = memory.get_stats()
print(f"Stats: {stats}")
```

---

## 📊 Performance Considerations

### Advantages of Pinecone
- ✅ Managed service (no local storage)
- ✅ Scalable (handles millions of vectors)
- ✅ Fast similarity search
- ✅ Built-in metadata filtering
- ✅ Multi-region support

### Considerations
- ⚠️ API rate limits (check your plan)
- ⚠️ Cost per vector operation
- ⚠️ Network latency (cloud-based)
- ⚠️ Metadata size limits (40KB)

---

## 🐛 Troubleshooting

### Error: "PINECONE_API_KEY not found"
- **Solution**: Add `PINECONE_API_KEY` to your `.env` file

### Error: "Could not connect to Pinecone index"
- **Solution**: 
  1. Verify index name matches your Pinecone index
  2. Check API key is valid
  3. Ensure index exists in Pinecone console

### Error: "Dimension mismatch"
- **Solution**: Ensure your Pinecone index is configured with dimension 1024

### Embedding Dimension Warning
- **Note**: The system automatically pads 384-dim embeddings to 1024
- This is expected behavior and works correctly

---

## 📚 Additional Resources

- [Pinecone Documentation](https://docs.pinecone.io/)
- [Pinecone Python Client](https://github.com/pinecone-io/pinecone-python-client)
- [Pinecone Console](https://app.pinecone.io/)

---

## ✅ Migration Checklist

- [x] Updated `memory/exact_memory.py`
- [x] Updated `memory/semantic_memory.py`
- [x] Updated `memory/memory_manager.py`
- [x] Updated `feedback/feedback_collector.py`
- [x] Updated `auth/tenant_manager.py`
- [x] Updated `auth/rbac.py`
- [x] Updated `requirements.txt`
- [x] Created migration documentation

---

**Status**: ✅ Migration Complete - All modules now use Pinecone!

