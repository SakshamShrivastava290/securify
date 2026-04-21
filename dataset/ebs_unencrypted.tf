resource "aws_ebs_volume" "bad_volume" {

  availability_zone = "us-east-1a"
  size = 10
  encrypted = false

}