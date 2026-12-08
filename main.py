import math as mt

import numpy as np
import soundfile as sf

SECONDS = 0.05
s1Data, s1Samplerate = sf.read("assets/samples/spy/Spy_stabtaunt15.wav")
s2Data, s2Samplerate = sf.read("assets/samples/spy/Spy_taunts09.wav")

print(s1Data, s1Samplerate)
print("Spy stabtaunt 15", len(s1Data), " elements")
print("Spy stabtaunt 15", len(s1Data) / s1Samplerate, " seconds")
print("Spy taunts 9", s2Data, s2Samplerate)
print("Spy taunts 9", len(s2Data), " elements")
print(len(s2Data) / s2Samplerate, " seconds")
if s1Data.ndim == 1:
	s1Data = np.column_stack([s1Data, s1Data])
if s2Data.ndim == 1:
	s2Data = np.column_stack([s2Data, s2Data])

assert s1Samplerate == s2Samplerate

fadeIndex = mt.floor(s1Samplerate * SECONDS)  # assert above
fadeIn = np.linspace(0.0, 1.0, fadeIndex)
fadeIn = np.column_stack([fadeIn, fadeIn])
fadeOut = np.linspace(1.0, 0.0, fadeIndex)
fadeOut = np.column_stack([fadeOut, fadeOut])

s3Data = np.concatenate(
	[
		s1Data[:-fadeIndex],
		s1Data[-fadeIndex:] * fadeOut + s2Data[:fadeIndex] * fadeIn,
		s2Data[fadeIndex:],
	]
)

sf.write("assets/output.wav", s3Data, s1Samplerate)
