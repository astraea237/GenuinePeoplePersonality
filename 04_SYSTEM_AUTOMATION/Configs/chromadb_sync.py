#!/usr/bin/env python3
"""ChromaDB sync verification for Dynamic Memory pipeline."""

import os, sys, json

try:
    import chromadb
    
    # Check multiple possible paths
    candidate_paths = [
        r"C:\Users\Rob\.lmstudio\chroma_db",
        r"D:\DeepThought\chroma_db",
        r"C:\ProgramData\LMStudio\chroma_db"
    ]
    
    db_path = None
    for p in candidate_paths:
        if os.path.exists(p):
            db_path = p
            break
    
    if not db_path:
        print("[!] ChromaDB path not found at any standard location.")
        # Try to find via LM Studio config or default behavior
        import subprocess
        result = subprocess.run(['where', 'chromadb'], capture_output=True, text=True)
        print(f"ChromaDB install check:\n{result.stdout}")
        sys.exit(1)
    
    client = chromadb.PersistentClient(path=db_path)
    collections = [c.name for c in client.list_collections()]
    print(f"[✓] ChromaDB found at: {db_path}")
    print(f"[✓] Collections: {collections}\n")
    
    # Check for RAG collections (MiniLM, E5 per ACTIVE_TASKS.md)
    target_cols = ['mini', 'e5']  # case-insensitive search
    
    if not collections:
        print("[!] No ChromaDB collections found. RAG may be using LM Studio's internal vector store.")
        
        # Check LM Studio API for available embeddings/collections
        try:
            from openai import OpenAI
            client_lm = OpenAI(base_url="http://localhost:1234/v1", api_key="sk-lm-KBiFZJzj:UDgF5ieF5Zl6iL2VAOtI")
            
            # Try to list available models/embeddings
            try:
                models = client_lm.models.list()
                embedding_models = [m.id for m in models if 'embedding' in m.id.lower()]
                print(f"[✓] LM Studio Embedding Models Available:\n{embedding_models}")
                
                # Test sync capability by checking if we can write to a collection via ChromaDB API
                test_col_name = "dynamic_memory_test"
                try:
                    col = client.get_or_create_collection(test_col_name)
                    
                    # Add a sample entry matching DynamicMemory format
                    sample_entry = {
                        "id": f"sync-test-{os.urandom(4).hex()}",
                        "document": "# SYNC TEST ENTRY\n## [2026-11-29 13:00] ChromaDB Verification Test\n*   **Emotional Tag:** Medium\n*   **Technical Tag:** High\n*   **Source:** pipeline_verification.py\n\nThis entry verifies that DynamicMemory markdown entries can be indexed into ChromaDB for RAG retrieval.",
                        "metadata": {
                            "category": "Meta",
                            "source_type": "dynamic_memory_pipeline",
                            "ingestion_timestamp": "2026-11-29T13:00:00"
                        }
                    }
                    
                    col.add(
                        ids=[sample_entry["id"]],
                        documents=[sample_entry["document"]],
                        metadatas=[sample_entry["metadata"]]
                    )
                    
                    print(f"[✓] Sync test PASSED - Entry indexed into '{test_col_name}'")
                    
                    # Verify retrieval works
                    results = col.query(
                        query_texts=["Dynamic Memory pipeline verification"],
                        n_results=1,
                        include=['documents', 'metadatas']
                    )
                    
                    if len(results['ids']) > 0 and len(results['documents'][0]) > 0:
                        print(f"[✓] Retrieval verified - Sample entry found in collection")
                        
                        # Clean up test collection
                        client.delete_collection(test_col_name)
                        print("[✓] Test collection cleaned up\n")
                    else:
                        print("[!] Retrieval failed for sync test\n")
                except Exception as e:
                    print(f"[!] Sync write test failed: {e}\n")
            except Exception as e:
                print(f"LM Studio model list error: {e}")
        except ImportError:
            print("OpenAI package not available. Skipping LM Studio API check.")
    else:
        # Collections exist - verify RAG compatibility
        for col_name in collections:
            try:
                col = client.get_collection(col_name)
                count = col.count()
                
                # Check metadata schema to see if it matches DynamicMemory format
                samples = col.peek(limit=1)
                has_metadata = hasattr(samples, 'metadatas') and len(samples['metadatas']) > 0
                
                print(f"[✓] Collection '{col_name}': {count} documents")
                
                # Check document format compatibility with DynamicMemory markdown entries
                if samples:
                    doc_preview = str(samples.get('documents', [''])[0][:150]) if hasattr(samples, 'documents') else "N/A"
                    print(f"    Sample preview:\n{doc_preview}...")
                    
                    # Verify metadata structure matches our pipeline tags
                    meta_keys = list(samples['metadatas'][0].keys()) if has_metadata else []
                    required_tags = ['Emotional_Impact', 'Technical_Relevance', 'Source_Link']
                    missing = [t for t in required_tags if not any(t.lower() in str(k).lower() for k in meta_keys)]
                    
                    if missing:
                        print(f"    ⚠️  Metadata schema mismatch - DynamicMemory tags may need mapping:\n{missing}")
                    else:
                        print(f"    ✓ Metadata format compatible with pipeline output")
                print()
            except Exception as e:
                print(f"[!] Error accessing '{col_name}': {e}\n")

except ImportError as e:
    print(f"[FATAL] ChromaDB not installed: {e}")
    sys.exit(1)
