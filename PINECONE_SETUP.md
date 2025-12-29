# Pinecone Setup Instructions

## 🚀 Quick Setup Guide

### Step 1: Install Pinecone Client

```bash
pip install pinecone-client>=3.0.0
```

### Step 2: Configure Environment Variables

Add to your `.env` file:

```env
PINECONE_API_KEY=your-pinecone-api-key-here
PINECONE_INDEX_NAME=airiskmanagement
```

### Step 3: Create Pinecone Index

You need to create the index in Pinecone Console first:

1. Go to [Pinecone Console](https://app.pinecone.io/)
2. Click "Create Index"
3. Configure:
   - **Name**: `airiskmanagement`
   - **Dimensions**: `1024`
   - **Metric**: `cosine`
   - **Region**: `us-east-1`
   - **Pod Type**: Choose based on your plan (e.g., `s1.x1`)

### Step 4: Verify Connection

```python
from memory.memory_manager import HybridMemoryManager

# This should connect successfully
memory = HybridMemoryManager()
print("✅ Pinecone connection successful!")
```

---

## 📋 Index Configuration Summary

| Setting | Value |
|---------|-------|
| Index Name | `airiskmanagement` |
| Dimensions | `1024` |
| Metric | `cosine` |
| Region | `us-east-1` |

---

## 🔍 Namespace Structure

The system uses the following namespaces in your Pinecone index:

- `exact` - Exact match cache (MD5 hashed queries)
- `semantic` - Semantic similarity search (with embeddings)
- `feedback` - Outcome feedback data
- `tenants` - Multi-tenant organization data
- `users` - User/RBAC data

---

## ⚙️ Advanced Configuration

### Custom Index Name

If you want to use a different index name:

```env
PINECONE_INDEX_NAME=my-custom-index-name
```

### Programmatic Index Creation (Optional)

```python
from pinecone import Pinecone
import os

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

# Create index if it doesn't exist
index_name = "airiskmanagement"
if index_name not in pc.list_indexes().names():
    pc.create_index(
        name=index_name,
        dimension=1024,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )
```

---

## ✅ Verification Checklist

- [ ] Pinecone API key added to `.env`
- [ ] Index name configured (or using default "airiskmanagement")
- [ ] Index created in Pinecone Console with 1024 dimensions
- [ ] `pinecone-client` package installed
- [ ] Test connection successful

---

## 🐛 Common Issues

### Issue: "PINECONE_API_KEY not found"
**Solution**: Ensure `.env` file has `PINECONE_API_KEY=your-key`

### Issue: "Index not found"
**Solution**: Create the index in Pinecone Console first

### Issue: "Dimension mismatch"
**Solution**: Ensure index is created with exactly 1024 dimensions

### Issue: "Region mismatch"
**Solution**: Ensure index is in `us-east-1` region (or update code if using different region)

---

## 📊 Cost Considerations

Pinecone pricing is based on:
- Number of vectors stored
- Number of queries
- Index type (serverless vs pod-based)

**Recommendations:**
- Start with serverless (pay-per-use)
- Monitor usage in Pinecone Console
- Consider pod-based for high-volume production

---

## 🔗 Resources

- [Pinecone Documentation](https://docs.pinecone.io/)
- [Pinecone Python Client](https://github.com/pinecone-io/pinecone-python-client)
- [Pinecone Console](https://app.pinecone.io/)
- [Pinecone Pricing](https://www.pinecone.io/pricing/)

---

**Ready to use!** Once configured, the system will automatically use Pinecone for all memory operations.

