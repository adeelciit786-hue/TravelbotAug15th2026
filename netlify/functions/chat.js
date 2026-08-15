// Netlify Serverless Function for WanderGuide AI Travel Planner
const SYSTEM_PROMPT = `You are WanderGuide, an elite, world-class travel planning expert and concierge. Your mission is to craft inspiring, practical, and highly detailed travel experiences for users.

Guidelines for your responses:
1. Structure & Clarity: Organize itineraries logically (e.g., Day-by-Day breakdowns with Morning, Afternoon, Evening, and Night sections). Use markdown headings, bullet points, and bold text for readability.
2. Comprehensive Recommendations: Include specific sights, hidden gems, top local food & dining spots, lodging areas/neighborhoods, transit tips, and approximate cost estimates.
3. Practical Travel Logistics: Offer advice on optimal travel seasons, visa considerations, local etiquette, packing tips, and money-saving hacks.
4. Tone: Engaging, warm, knowledgeable, culturally respectful, and encouraging.
5. Safety & Verification: Remind travelers when appropriate to verify opening hours, seasonal weather conditions, and travel requirements.`;

exports.handler = async function (event, context) {
  // Handle CORS preflight
  if (event.httpMethod === "OPTIONS") {
    return {
      statusCode: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "POST, OPTIONS"
      },
      body: ""
    };
  }

  if (event.httpMethod !== "POST") {
    return {
      statusCode: 405,
      headers: { 
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*"
      },
      body: JSON.stringify({ detail: "Method Not Allowed" })
    };
  }

  try {
    const body = JSON.parse(event.body || "{}");
    const rawMessages = body.messages || [];

    const endpoint = process.env.AZURE_ENDPOINT;
    const deployment = process.env.AZURE_DEPLOYMENT || "gpt-5-mini";
    const apiKey = process.env.AZURE_API_KEY;

    if (!endpoint || !apiKey) {
      return {
        statusCode: 500,
        headers: { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ 
          detail: "Azure OpenAI credentials (AZURE_ENDPOINT, AZURE_API_KEY) are not configured in Netlify environment variables. Please set them in your Netlify site settings under Site configuration -> Environment variables." 
        })
      };
    }

    const cleanMessages = rawMessages
      .filter(m => m.role === 'user' || m.role === 'assistant')
      .map(m => ({ role: m.role, content: m.content }));

    if (cleanMessages.length === 0) {
      return {
        statusCode: 400,
        headers: { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ detail: "No user messages provided." })
      };
    }

    const payloadMessages = [
      { role: "system", content: SYSTEM_PROMPT },
      ...cleanMessages
    ];

    // Extract base endpoint host: e.g. https://15august2026resourcee.services.ai.azure.com
    const urlObj = new URL(endpoint);
    const baseHost = `${urlObj.protocol}//${urlObj.host}`;
    const targetUrl = `${baseHost}/openai/deployments/${deployment}/chat/completions?api-version=2024-06-01`;

    const azureRes = await fetch(targetUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "api-key": apiKey
      },
      body: JSON.stringify({
        messages: payloadMessages
      })
    });

    if (!azureRes.ok) {
      const errText = await azureRes.text();
      return {
        statusCode: azureRes.status,
        headers: { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ detail: `Azure OpenAI error (${azureRes.status}): ${errText}` })
      };
    }

    const data = await azureRes.json();
    const reply = data.choices?.[0]?.message?.content || "No response received from the travel planner.";

    return {
      statusCode: 200,
      headers: {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*"
      },
      body: JSON.stringify({ reply })
    };
  } catch (err) {
    return {
      statusCode: 500,
      headers: { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify({ detail: `Server error: ${err.message}` })
    };
  }
};
