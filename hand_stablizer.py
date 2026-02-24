from google.protobuf.json_format import MessageToDict
from numpy import average

# from thumb to pinky
HAND_CONNECTIONS=[  ( 1, 2),( 2, 3),( 3, 4),
                    ( 5, 6),( 6, 7),( 7, 8),
                    ( 9,10),(10,11),(11,12),
                    (13,14),(14,15),(15,16),
                    (17,18),(18,19),(19,20)]

class HandStabilizer:
    def __init__(self,buffer_length=5):
        self.buffer_length=buffer_length
        self.tracking = {}
    
    def update(self,result):
        # for all tracking hands, if buffer too long, pop the oldest
        for key in self.tracking:
            if len(self.tracking[key]["data"])>=self.buffer_length:
                self.tracking[key]["data"].pop(0)
            self.tracking[key]["data"].append((None,.5))

        # for all passed-in results, match to exising ones and store in local variable for processing.
        if result.multi_hand_landmarks:
            for hand_id, hand_landmarks in enumerate(result.multi_hand_landmarks):
                lr = MessageToDict(result.multi_handedness[hand_id])["classification"][0]
                lr = lr["score"] if lr["index"]==1 else 1- lr["score"]
                hand_lm = []
                for lm_id in range(21):
                    hand_lm.append({
                        "x":hand_landmarks.landmark[lm_id].x,
                        "y":hand_landmarks.landmark[lm_id].y,
                        "z":hand_landmarks.landmark[lm_id].z,
                        "visibility":hand_landmarks.landmark[lm_id].visibility
                        })
                a=None
                lowest_error = 5
                for key in self.tracking:
                    past_hand_lm=self.tracking[key]["current"]["lm"]
                    error=0
                    for i in range(20):
                        error += (past_hand_lm[i]["x"]-hand_lm[i]["x"])**2+(past_hand_lm[i]["y"]-hand_lm[i]["y"])**2
                    
                    if (error < lowest_error):
                        a=key
                        lowest_error=error

                if(a==None):
                    a=self.getFreeId()
                    self.tracking[a]={"data":[(None,.5)],"current":{"lm":[],"lr":.5}}
                    for lm_id in range(21):
                        self.tracking[a]["current"]["lm"].append({"n":0,"x":0,"y":0,"z":0})

                self.tracking[a]["data"][-1]=(hand_lm,lr)
            
        # remove tracking hands that haven't been seen in a while
        tbr=[]
        for key in self.tracking:
            de=True
            for frame in self.tracking[key]["data"]:
                if frame[0]!=None:
                    de=False
                    break
            if de:
                tbr.append(key)
        for key in tbr:
            del self.tracking[key]

        # process the results.
        for key in self.tracking:

            self.tracking[key]["current"]["lr"] = average([x[1] for x in self.tracking[key]["data"]])

            # takes average over time for stablization. the importance fall off exponentially
            # invisible frames also has less importance
            for id,data in enumerate(self.tracking[key]["data"]):
                if data[0]==None: 
                    continue

                for lm_id in range(21):

                    f=2**(-len(self.tracking[key]["data"])+id+2)

                    if not data[0][lm_id]["visibility"]:
                        f/=2

                    self.tracking[key]["current"]["lm"][lm_id]["x"]+=data[0][lm_id]["x"]*f
                    self.tracking[key]["current"]["lm"][lm_id]["y"]+=data[0][lm_id]["y"]*f
                    self.tracking[key]["current"]["lm"][lm_id]["z"]+=data[0][lm_id]["z"]*f
                    self.tracking[key]["current"]["lm"][lm_id]["n"]+=f
            
            for lm_id in range(21):
                self.tracking[key]["current"]["lm"][lm_id]["x"]/=self.tracking[key]["current"]["lm"][lm_id]["n"]
                self.tracking[key]["current"]["lm"][lm_id]["y"]/=self.tracking[key]["current"]["lm"][lm_id]["n"]
                self.tracking[key]["current"]["lm"][lm_id]["z"]/=self.tracking[key]["current"]["lm"][lm_id]["n"]
                self.tracking[key]["current"]["lm"][lm_id]["n"]=1
        
            
    def getRenderLine(self):
        ret=[]
        for key in self.tracking:
            for jointa,jointb in HAND_CONNECTIONS:
                ret.append(([
                    self.tracking[key]["current"]["lm"][jointa]["x"]*1920,
                    self.tracking[key]["current"]["lm"][jointa]["y"]*1080,
                    self.tracking[key]["current"]["lm"][jointb]["x"]*1920,
                    self.tracking[key]["current"]["lm"][jointb]["y"]*1080],
                    {"fill":'#%02x%02x%02x' % (
                            0 if self.tracking[key]["current"]["lr"]>.5 else 255,
                            255 if self.tracking[key]["current"]["lr"]>.5 else 0,
                            255)}))
        return ret
            
    
    def getFreeId(self):
        ret=0
        while ret in self.tracking:
            ret+=1
        return ret
        

        

            


                        
