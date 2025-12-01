import sys
from time import time
HEADER_SIZE = 12

class RtpPacket:	
	header = bytearray(HEADER_SIZE)
	
	def __init__(self):
		pass
		
	def encode(self, version, padding, extension, cc, seqnum, marker, pt, ssrc, payload):
		"""Encode the RTP packet with header fields and payload."""
		# Use a 32-bit timestamp (here using current epoch seconds)
		timestamp = int(time()) & 0xFFFFFFFF

		# Create fresh header
		header = bytearray(HEADER_SIZE)

		# Validate / mask inputs to proper bit widths
		version = (version & 0x03)          # 2 bits
		padding = (1 if padding else 0) & 0x01   # 1 bit
		extension = (1 if extension else 0) & 0x01 # 1 bit
		cc = cc & 0x0F                      # 4 bits
		marker = (1 if marker else 0) & 0x01 # 1 bit
		pt = pt & 0x7F                      # 7 bits
		seqnum = seqnum & 0xFFFF            # 16 bits
		ssrc = ssrc & 0xFFFFFFFF            # 32 bits

		# Byte 0: V(2) | P(1) | X(1) | CC(4)
		header[0] = (version << 6) | (padding << 5) | (extension << 4) | cc

		# Byte 1: M(1) | PT(7)
		header[1] = (marker << 7) | (pt & 0x7F)

		# Bytes 2-3: sequence number (big-endian)
		header[2] = (seqnum >> 8) & 0xFF
		header[3] = seqnum & 0xFF

		# Bytes 4-7: timestamp (big-endian)
		header[4] = (timestamp >> 24) & 0xFF
		header[5] = (timestamp >> 16) & 0xFF
		header[6] = (timestamp >> 8) & 0xFF
		header[7] = timestamp & 0xFF

		# Bytes 8-11: SSRC (big-endian)
		header[8]  = (ssrc >> 24) & 0xFF
		header[9]  = (ssrc >> 16) & 0xFF
		header[10] = (ssrc >> 8) & 0xFF
		header[11] = ssrc & 0xFF

		# Attach header and payload to the object
		self.header = header
		# Ensure payload is bytes/bytearray
		self.payload = payload if isinstance(payload, (bytes, bytearray)) else bytes(payload)
		
	def decode(self, byteStream):
		"""Decode the RTP packet."""
		self.header = bytearray(byteStream[:HEADER_SIZE])
		self.payload = byteStream[HEADER_SIZE:]
	
	def version(self):
		"""Return RTP version."""
		return int(self.header[0] >> 6)
	
	def seqNum(self):
		"""Return sequence (frame) number."""
		seqNum = self.header[2] << 8 | self.header[3]
		return int(seqNum)
	
	def timestamp(self):
		"""Return timestamp."""
		timestamp = self.header[4] << 24 | self.header[5] << 16 | self.header[6] << 8 | self.header[7]
		return int(timestamp)
	
	def payloadType(self):
		"""Return payload type."""
		pt = self.header[1] & 127
		return int(pt)
	
	def getPayload(self):
		"""Return payload."""
		return self.payload
		
	def getPacket(self):
		"""Return RTP packet."""
		return self.header + self.payload