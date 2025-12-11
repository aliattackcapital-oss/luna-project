import React, { useEffect, useState } from "react";
import { RetellWebClient } from "retell-client-js-sdk";
import { motion, useAnimation } from "framer-motion";
import { LampContainer } from "@/components/ui/lamp";
import { Mic, MicOff } from "lucide-react";

const retelAPI = new RetellWebClient();

function App() {
  const [isCallStarted, setIsCallStarted] = useState(false);
  const [isActive, setIsActive] = useState(false);
  const [isInitializing, setIsInitializing] = useState(false);
  const controls = useAnimation();

  useEffect(() => {
    // Set up event listeners for RetellWebClient
    retelAPI.on("conversationEnded", () => {
      console.log("Conversation ended");
      setIsCallStarted(false);
      setIsActive(false);
    });
    
    retelAPI.on("error", (error) => {
      console.error("RetellWebClient error:", error);
      setIsCallStarted(false);
      setIsActive(false);
    });
    
    retelAPI.on("update", (update) => {
      console.log("Call update:", update);
      if (update.call?.call_status) {
        console.log("Call status:", update.call.call_status);
      }
      // Log transcripts to see if conversation is happening
      if (update.transcript) {
        console.log("Transcript:", update.transcript);
      }
    });
    
    retelAPI.on("metadata", (metadata) => {
      console.log("Call metadata:", metadata);
    });

    // Listen for audio events to verify microphone is working
    retelAPI.on("audio", (audio) => {
      console.log("Audio event:", audio);
    });

    // Cleanup on unmount
    return () => {
      retelAPI.stopCall();
    };
  }, []);

  const handleClick = async () => {
    if (isInitializing) return;

    setIsActive(!isActive);

    if (!isActive) {
      setIsInitializing(true);
      try {
        const apiKey = import.meta.env.VITE_RETELL_API_KEY;
        const agentId = import.meta.env.VITE_RETELL_AGENT_ID;
        
        if (!apiKey || !agentId) {
          console.error("Missing API credentials:", { apiKey: !!apiKey, agentId: !!agentId });
          setIsActive(false);
          return;
        }

        // Ensure Authorization header is properly formatted
        // According to Retell docs: Authorization: Bearer YOUR_API_KEY
        const authHeader = apiKey.startsWith('Bearer ') ? apiKey : `Bearer ${apiKey}`;
        
        console.log("Creating web call with:", {
          endpoint: "https://api.retellai.com/v2/create-web-call",
          agentId: agentId,
          hasApiKey: !!apiKey
        });

        const response = await fetch("https://api.retellai.com/v2/create-web-call", {
          method: "POST",
          headers: {
            Authorization: authHeader,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ agent_id: agentId }),
        });

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({ message: response.statusText }));
          console.error("API Error:", {
            status: response.status,
            statusText: response.statusText,
            error: errorData
          });
          setIsActive(false);
          return;
        }

        const callInformation = await response.json();

        if (callInformation?.access_token) {
          console.log("Starting call with access token...");
          
          try {
            // Request microphone access first to ensure permissions are granted
            try {
              const testStream = await navigator.mediaDevices.getUserMedia({ 
                audio: {
                  echoCancellation: true,
                  noiseSuppression: true,
                  autoGainControl: true
                } 
              });
              console.log("Microphone access granted");
              // Stop test stream - RetellWebClient will request its own stream
              testStream.getTracks().forEach(track => track.stop());
            } catch (micError) {
              console.error("Microphone permission error:", micError);
              if (micError.name === 'NotAllowedError' || micError.name === 'PermissionDeniedError') {
                alert("Microphone permission is required. Please allow microphone access and try again.");
              } else {
                alert("Error accessing microphone: " + micError.message);
              }
              setIsActive(false);
              return;
            }
            
            // Start the call - RetellWebClient will request microphone access
            await retelAPI.startCall({
              accessToken: callInformation.access_token,
            });
            
            setIsCallStarted(true);
            console.log("Call started successfully - microphone should be enabled!");
            console.log("Speak now - Luna should be able to hear you!");
          } catch (callError) {
            console.error("Error starting call:", callError);
            setIsActive(false);
          }
        } else {
          console.error("No access token in response:", callInformation);
          setIsActive(false);
        }
      } catch (error) {
        console.error("Failed to start voice bot:", error);
        setIsActive(false);
      } finally {
        setIsInitializing(false);
      }
    } else {
      retelAPI.stopCall();
      setIsCallStarted(false);
    }

    controls.start({
      scale: [1, 1.2, 1],
      transition: { duration: 0.5 },
    });
  };

  return (
    <LampContainer>
      <motion.h1
        initial={{ opacity: 0.5, y: 100 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{
          delay: 0.3,
          duration: 0.8,
          ease: "easeInOut",
        }}
        className="mt-8 py-4 text-center text-4xl font-medium tracking-tight text-white md:text-7xl drop-shadow-[0_0_15px_rgba(255,255,255,0.8)]"
      >
        Luna <br /> Voice Facilitator
      </motion.h1>

      <motion.button
        animate={controls}
        onClick={handleClick}
        className={`relative mt-24 bg-gradient-to-r p-8 rounded-full transition-all duration-500 group z-50
                   ${
                     isActive
                       ? "from-emerald-400 to-cyan-400 shadow-[0_0_3rem_0_rgba(52,211,153,0.4)]"
                       : "from-cyan-500 to-blue-500 shadow-[0_0_2rem_0_rgba(6,182,212,0.3)]"
                   } hover:shadow-[0_0_4rem_0_rgba(34,211,238,0.5)] hover:scale-110`}
        aria-label={isActive ? "Stop Voice Facilitator" : "Start Voice Facilitator"}
        disabled={isInitializing}
      >
        {isActive ? (
          <Mic className="w-10 h-10 text-white animate-pulse" />
        ) : (
          <MicOff className="w-10 h-10 text-white group-hover:animate-pulse" />
        )}
        <div
          className={`absolute -top-12 left-1/2 -translate-x-1/2 whitespace-nowrap
                        text-sm font-medium ${
                          isActive ? "text-emerald-400" : "text-cyan-400"
                        }`}
        >
          {isInitializing ? "Initializing..." : isActive ? "Listening..." : "Click to Start"}
        </div>
      </motion.button>
    </LampContainer>
  );
}

export default App;
