# Recent Changes - Document Attribute Extraction Platform

## Version 1.1 - Updated Models & .env Support

### 🎯 New Features

#### 1. Environment Variable Support (.env file)
- **What**: You can now store your OpenRouter API key in a `.env` file
- **Why**: More secure and convenient than entering the key manually each time
- **How to use**:
  ```bash
  # Copy the example file
  cp .env.example .env

  # Edit .env and add your API key
  OPENROUTER_API_KEY=your_actual_api_key_here
  DEFAULT_MODEL=anthropic/claude-sonnet-4.5
  ```

#### 2. Updated Model List (20 Latest Models)
The platform now includes the **latest and most popular models** from OpenRouter:

**🆓 Free Models** (No API costs!)
- **Grok 4 Fast (free)** - X.AI's fast and capable model
- **DeepSeek V3.1 (free)** - Great for coding and reasoning

**💎 Premium Models** (Top performers)
1. **Grok Code Fast 1** - 1.05T tokens processed
2. **Claude Sonnet 4.5** ⭐ NEW - Latest and most capable
3. **Gemini 2.5 Flash** - Ultra-fast with 1M context
4. **Claude Sonnet 4** - Powerful and balanced
5. **GPT-5** - Most advanced OpenAI model
6. **Gemini 2.5 Pro** - 2M token context window
7. **GPT-4.1 Mini** - Cost-effective and fast
8. **Gemini 2.0 Flash** - Massive context window
9. **Gemini 2.5 Flash Lite** - Extremely economical
10. **DeepSeek V3 0324** - Cost-effective reasoning
11. **Grok 4 Fast (paid)** - Enhanced performance
12. **Gemma 3 12B** - Google's lightweight model
13. **Claude 3.7 Sonnet** - Reliable and capable
14. **GLM 4.6** - Z-AI's newest release
15. **GPT-OSS-20B** - Open-source 20B model
16. **GPT-OSS-120B** - Open-source 120B model
17. **GPT-4o Mini** - Most popular mini model
18. **Llama 3.1 8B Instruct** - Very affordable

### 📋 What Changed

**Files Modified:**
- `config/models.py` - Updated with 20 latest models
- `utils/helpers.py` - Added .env file loading
- `app.py` - Added .env support indicator
- `.env.example` - Updated with new model options
- `README.md` - Updated documentation

**New Features:**
- Free models marked with 🆓 emoji in dropdown
- Auto-load API key from .env on startup
- Display info message when API key loaded from .env
- Support for custom models still available

### 🚀 How to Use

1. **Create .env file**:
   ```bash
   cp .env.example .env
   ```

2. **Edit .env and add your OpenRouter API key**:
   ```env
   OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxx
   DEFAULT_MODEL=anthropic/claude-sonnet-4.5
   ```

3. **Restart the application**:
   ```bash
   python -m streamlit run app.py
   ```

4. **Select a model** - Try the free models first!
   - Grok 4 Fast (free) - Great for general use
   - DeepSeek V3.1 (free) - Excellent for reasoning

### 💡 Recommendations

**For Document Extraction:**
1. **Claude Sonnet 4.5** - Best overall accuracy
2. **Gemini 2.5 Flash** - Fast and affordable
3. **Grok 4 Fast (free)** - No cost, good quality
4. **GPT-4.1 Mini** - Good balance of speed and cost

**For Large Documents:**
- **Gemini 2.5 Pro** - 2M token context
- **Gemini 2.0 Flash** - 1M token context

**For Budget-Conscious:**
- **Grok 4 Fast (free)** - Completely free
- **DeepSeek V3.1 (free)** - Completely free
- **Gemini 2.5 Flash Lite** - Extremely cheap
- **Llama 3.1 8B** - Very affordable

### 🔒 Security Note

**IMPORTANT**: Never commit your `.env` file to git!
- The `.env` file is already in `.gitignore`
- Only commit `.env.example` with placeholder values
- Keep your API key secure

### 📝 Configuration Options

You can configure these in your `.env` file:

```env
# Required
OPENROUTER_API_KEY=your_api_key_here

# Optional (with defaults)
DEFAULT_MODEL=anthropic/claude-sonnet-4.5
DEFAULT_CONFIDENCE_THRESHOLD=0.7
DEFAULT_STRATEGY=single-shot
MAX_FILE_SIZE_MB=50
REQUEST_TIMEOUT_SECONDS=60
```

### 🐛 Bug Fixes
- Fixed text area minimum height validation (68px)
- Improved error handling for model selection

---

**Date**: 2025-10-06
**Version**: 1.1.0
**Status**: ✅ Stable and Ready for Use
